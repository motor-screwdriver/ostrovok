"""Этапы качества списка отелей в БД: registry (звёзды/категория), flags (дубликаты, не-отели), describe,
websites (страница отеля вместо главной сайта сети).

Никого не удаляют: отели, которые не стоит показывать, помечаются ключом `exclude` в raw их записей
hotel_source_links ({reason, detail, of}); backend фильтрует по `NOT (raw ? 'exclude')`.
"""

import re
from collections import defaultdict
from typing import Any

import psycopg
import structlog

from odin_data.bootstrap import Settings
from odin_data.domain.chain_pages import hotel_page
from odin_data.domain.descriptions import describe
from odin_data.domain.hotel_quality import Entry, find_flags
from odin_data.domain.matching import address_key
from odin_data.domain.websites import chain_root, pick_website, shared_domains
from odin_data.infrastructure import db
from odin_data.infrastructure.hotel_sources import load_registry
from odin_data.infrastructure.http import SourceUnavailable

log = structlog.get_logger()
ADDR = re.compile(r"^(.+?)[\s,]+(\d+)")


def registry(s: Settings) -> None:
    """Перечитывает реестр туризма в raw ссылок tourism_registry уже загруженных отелей (звёзды, Gran luxe)."""
    try:
        fresh = {c.source_id: c.raw for c in load_registry(s.cache_dir)}
    except SourceUnavailable as exc:
        raise SystemExit(f"реестр туризма недоступен: {exc}") from exc
    with db.connect(s.database_url) as conn:
        rows = conn.execute(
            "SELECT source_id, raw FROM hotel_source_links WHERE source = 'tourism_registry'"
        ).fetchall()
        changed = 0
        for sid, raw in rows:
            new = {**raw, **fresh[sid]} if sid in fresh else raw
            if new != raw:
                conn.execute(
                    "UPDATE hotel_source_links SET raw = %s WHERE source = 'tourism_registry' AND source_id = %s",
                    (db.jdump(new), sid),
                )
                changed += 1
        conn.commit()
    log.info("registry_refreshed", links=len(rows), changed=changed)


def _address_key(addr: str | None) -> str | None:
    m = ADDR.match(addr or "")
    return address_key(m.group(1), m.group(2)) if m else None


def _entry(row: tuple[Any, ...], links: list[tuple[str, str, dict[str, Any]]]) -> Entry:
    hid, name, x, y, addr, website = row
    reg: tuple[str | None, dict[str, Any]] = next(
        ((sid, r) for src, sid, r in links if src == "tourism_registry"), (None, {})
    )
    tags: dict[str, Any] = next((r.get("tags", {}) for src, _, r in links if src == "osm"), {})
    places = str(reg[1].get("total_places") or "")
    return Entry(
        str(hid), name, x, y, _address_key(addr), reg[0], int(places) if places.isdigit() else None,
        reg[1].get("modalitat"), any(src == "bcn_hotels" for src, _, _ in links), len({src for src, _, _ in links}),
        bool(website or tags.get("website")), "stars" in tags,
    )  # fmt: skip


def entries(conn: psycopg.Connection[Any]) -> list[Entry]:
    links: dict[Any, list[tuple[str, str, dict[str, Any]]]] = defaultdict(list)
    for hid, src, sid, raw in conn.execute("SELECT hotel_id, source, source_id, raw FROM hotel_source_links"):
        links[hid].append((src, sid, raw))
    hotels = conn.execute("SELECT id, name, ST_X(geom), ST_Y(geom), address, website FROM hotels").fetchall()
    return [_entry(row, links[row[0]]) for row in hotels]


def flags(s: Settings) -> None:
    """Помечает дубликаты и не-отели (идемпотентно: старые пометки снимаются и ставятся заново)."""
    with db.connect(s.database_url) as conn:
        found = find_flags(entries(conn))
        conn.execute("UPDATE hotel_source_links SET raw = raw - 'exclude' WHERE raw ? 'exclude'")
        for key, f in found.items():
            mark = db.jdump({"exclude": {"reason": f.reason, "detail": f.detail, "of": f.of}})
            conn.execute("UPDATE hotel_source_links SET raw = raw || %s::jsonb WHERE hotel_id = %s", (mark, key))
        conn.commit()
    by_reason = {r: sum(f.reason == r for f in found.values()) for r in sorted({f.reason for f in found.values()})}
    log.info("flags_set", total=len(found), **by_reason)


DESCRIPTION_SQL = """
SELECT h.id, d.name,
  (SELECT raw FROM hotel_source_links WHERE hotel_id = h.id AND source = 'tourism_registry'),
  (SELECT raw->'tags' FROM hotel_source_links WHERE hotel_id = h.id AND source = 'osm' LIMIT 1)
FROM hotels h LEFT JOIN districts d ON d.code = h.district_code"""


def descriptions(s: Settings) -> None:
    """hotels.description из реестра туризма и тега OSM description (без LLM, только факты источников)."""
    with db.connect(s.database_url) as conn:
        rows = conn.execute(DESCRIPTION_SQL).fetchall()
        filled = 0
        for hid, district, reg, tags in rows:
            if text := describe(reg, tags or {}, district):
                conn.execute("UPDATE hotels SET description = %s WHERE id = %s", (text, hid))
                filled += 1
        conn.commit()
    log.info("descriptions_set", hotels=len(rows), filled=filled)


def _site_candidates(raw: dict[str, Any]) -> list[str | None]:
    tags = raw.get("tags") or {}
    return [raw.get("website"), tags.get("website"), tags.get("contact:website")]


def websites(s: Settings) -> None:
    """Главная сайта сети в hotels.website → страница отеля из OSM/Overture (идемпотентно; нет страницы — как было)."""
    with db.connect(s.database_url) as conn:
        hotels = conn.execute("SELECT id, name, website FROM hotels").fetchall()
        alts: dict[Any, list[str | None]] = defaultdict(list)
        for hid, raw in conn.execute("SELECT hotel_id, raw FROM hotel_source_links"):
            alts[hid] += _site_candidates(raw)
        shared = shared_domains(w for _, _, w in hotels)
        changed = 0
        for hid, name, website in hotels:
            new = pick_website([website, *alts[hid]], name, shared) or website
            built = hotel_page(new, name, shared)
            if built and built != new:
                new = built  # страница отеля сети по шаблону имени: промах даёт 404 и безвреден
            if new and new != website:
                conn.execute("UPDATE hotels SET website = %s WHERE id = %s", (new, hid))
                changed += 1
        conn.commit()
    left = sum(chain_root(w, shared) for _, _, w in hotels)
    log.info("websites_fixed", hotels=len(hotels), changed=changed, chain_roots_before=left)
