"""OSM: обрезка PBF (osmium в docker) и загрузка в osm_features через pyosmium."""

import json
import subprocess
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import osmium
import psycopg
import shapely
import structlog

from odin_data.domain.matching import Candidate, address_key
from odin_data.domain.osm_kinds import classify, is_area_way
from odin_data.infrastructure import db
from odin_data.infrastructure.geo import to_utm

log = structlog.get_logger()
COLUMNS = ("osm_type", "osm_id", "kind", "name", "tags", "geom")
HOTEL_TOURISM = frozenset({"hotel"})


def pbf_header(pbf: Path) -> dict[str, str]:
    """Репликационные поля заголовка PBF (osmium extract их не переносит — снимок Geofabrik читаем из исходника)."""
    h = osmium.io.Reader(str(pbf)).header()
    return {k: h.get(k) for k in ("osmosis_replication_timestamp", "osmosis_replication_sequence_number") if h.get(k)}


def snapshot_meta(clip: Path, source: Path | None) -> dict[str, str]:
    """Реальная дата снимка Geofabrik: sidecar клипа -> заголовок исходника -> заголовок клипа. {} — не определить."""
    side = clip.with_suffix(".json")
    if side.exists():
        meta: dict[str, str] = json.loads(side.read_text(encoding="utf-8"))
        return meta
    hdr = pbf_header(source) if source and source.exists() else pbf_header(clip)
    ts = hdr.get("osmosis_replication_timestamp")
    if not ts:
        return {}
    meta = {"snapshot": ts[:10], "timestamp": ts, "sequence": hdr.get("osmosis_replication_sequence_number", "")}
    side.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return meta


def clip_pbf(src: Path, dest: Path, bbox: tuple[float, float, float, float]) -> Path:
    """osmium extract в одноразовом debian-контейнере (локально osmium-tool не ставим).

    Паромы (route=ferry) выкидываются: complete_ways тянет их целиком до Мальорки и Италии, и GraphHopper
    на импорте качает ~40 тайлов высот по всему Средиземноморью вместо двух барселонских (офлайн — падает).
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    box = ",".join(str(v) for v in bbox)
    tmp = f"/out/{dest.name}.tmp.osm.pbf"
    cmd = (
        "apt-get update -qq >/dev/null && apt-get install -y -qq osmium-tool >/dev/null && "
        f"osmium extract --bbox {box} --strategy complete_ways --overwrite -o {tmp} /in/{src.name} && "
        f"osmium tags-filter -i -R {tmp} w/route=ferry --overwrite -o /out/{dest.name} && rm {tmp}"
    )
    subprocess.run(
        ["docker", "run", "--rm", "-v", f"{src.parent.resolve()}:/in:ro", "-v", f"{dest.parent.resolve()}:/out",
         "debian:bookworm-slim", "bash", "-c", cmd],
        check=True,
    )  # fmt: skip
    return dest


def _shape_and_wkb(obj: Any, fab: Any, tags: dict[str, str]) -> tuple[str, str, int, bytes] | None:
    if obj.is_node():
        return "point", "node", obj.id, fab.create_point(obj)
    if obj.is_way():
        if obj.is_closed() and is_area_way(tags):
            return None  # придёт как area
        return "line", "way", obj.id, fab.create_linestring(obj)
    if obj.is_area():
        if obj.from_way() and not is_area_way(tags):
            return None
        return "area", "way" if obj.from_way() else "relation", obj.orig_id(), fab.create_multipolygon(obj)
    return None


def iter_osm(pbf: Path) -> Iterator[tuple[str, int, str, dict[str, str], bytes]]:
    fab = osmium.geom.WKBFactory()
    for obj in osmium.FileProcessor(str(pbf)).with_locations().with_areas():
        tags = {t.k: t.v for t in obj.tags}
        if not tags:
            continue
        try:
            got = _shape_and_wkb(obj, fab, tags)
        except (RuntimeError, osmium.InvalidLocationError):
            continue
        if got is None:
            continue
        shape, osm_type, osm_id, wkb = got
        kind = classify(tags, shape)
        if kind:
            yield osm_type, osm_id, kind, tags, bytes.fromhex(wkb) if isinstance(wkb, str) else wkb


def load_osm(conn: psycopg.Connection[Any], pbf: Path) -> list[Candidate]:
    """Перезаливает osm_features целиком; возвращает отели-кандидаты (tourism=hotel с именем)."""
    meta: list[tuple[str, int, str, dict[str, str]]] = []
    wkbs: list[bytes] = []
    for osm_type, osm_id, kind, tags, wkb in iter_osm(pbf):
        meta.append((osm_type, osm_id, kind, tags))
        wkbs.append(wkb)
    geoms = to_utm(shapely.from_wkb(np.array(wkbs, dtype=object)))
    rows = (
        (t, i, k, tags.get("name"), db.jdump(tags), db.ewkb(g)) for (t, i, k, tags), g in zip(meta, geoms, strict=True)
    )
    conn.execute("TRUNCATE osm_features RESTART IDENTITY")
    n = db.copy_rows(conn, "osm_features", COLUMNS, rows)
    log.info("osm_loaded", rows=n)
    return [_candidate(t, i, tags, g) for (t, i, _, tags), g in zip(meta, geoms, strict=True) if _is_hotel(tags)]


def load_trees(conn: psycopg.Connection[Any], pbf: Path) -> int:
    """Аддитивно: перезаливает только kind='tree' (остальной osm_features не трогаем). Идемпотентно."""
    fab = osmium.geom.WKBFactory()
    rows = []
    nodes: Any = osmium.FileProcessor(str(pbf), osmium.osm.NODE).with_filter(osmium.filter.KeyFilter("natural"))
    for node in nodes:
        tags = {t.k: t.v for t in node.tags}
        if classify(tags, "point") == "tree":
            rows.append(("node", node.id, "tree", tags.get("name"), db.jdump(tags), fab.create_point(node.location)))
    geoms = to_utm(shapely.from_wkb(np.array([bytes.fromhex(r[5]) for r in rows], dtype=object)))
    conn.execute("DELETE FROM osm_features WHERE kind = 'tree'")
    out = ((t, i, k, n, tg, db.ewkb(g)) for (t, i, k, n, tg, _), g in zip(rows, geoms, strict=True))
    return db.copy_rows(conn, "osm_features", COLUMNS, out)


def _is_hotel(tags: dict[str, str]) -> bool:
    return tags.get("tourism") in HOTEL_TOURISM and bool(tags.get("name"))


def _candidate(osm_type: str, osm_id: int, tags: dict[str, str], geom: Any) -> Candidate:
    pt = geom if geom.geom_type == "Point" else geom.representative_point()
    addr = address_key(tags.get("addr:street"), tags.get("addr:housenumber"))
    return Candidate("osm", f"{osm_type}/{osm_id}", tags["name"], pt.x, pt.y, addr, {"tags": tags})


def osm_hotel_candidates(conn: psycopg.Connection[Any]) -> list[Candidate]:
    """Отели из уже загруженного osm_features (без повторного разбора PBF)."""
    sql = (
        "SELECT osm_type, osm_id, tags, ST_X(ST_PointOnSurface(geom)), ST_Y(ST_PointOnSurface(geom)) "
        "FROM osm_features WHERE kind = 'poi' AND tags->>'tourism' = 'hotel' AND name IS NOT NULL"
    )
    out = []
    for t, i, tags, x, y in conn.execute(sql).fetchall():
        addr = address_key(tags.get("addr:street"), tags.get("addr:housenumber"))
        out.append(Candidate("osm", f"{t}/{i}", tags["name"], x, y, addr, {"tags": tags}))
    return out
