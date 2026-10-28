"""Этап media_extra: ещё фото к Commons (этап media) — галерея отеля на Островке, официальный сайт отеля, Openverse
(CC, без ключа) и Flickr (FLICKR_API_KEY). Перезаливаются только строки своих источников; источник, который лёг у
большинства отелей, свои старые строки сохраняет. Потолок рилса (10 фото) режет API по MEDIA_ORDER."""

import datetime
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import structlog

from odin_data.bootstrap import Settings
from odin_data.domain.media_match import Photo, name_tokens, pick
from odin_data.domain.websites import chain_root, shared_domains
from odin_data.infrastructure import db, flickr, openverse, ostrovok, site_images
from odin_data.infrastructure.http import SourceUnavailable

log = structlog.get_logger()
COLUMNS = ("hotel_id", "url", "thumb_url", "source", "license", "author", "title")
SOURCE = {"ostrovok": "ostrovok", "website": "hotel_website", "openverse": "openverse", "flickr": "flickr"}
PER_SOURCE = {"ostrovok": 10, "website": 6, "flickr": 6, "openverse": 5}
MAX_FAILED_SHARE = 0.5
HOTELS_SQL = """SELECT h.id, h.name, h.lat, h.lon, h.website,
  (SELECT array_agg(m.url) FROM hotel_media m WHERE m.hotel_id = h.id AND m.source <> ALL(%s)), h.address
FROM hotels h
WHERE NOT EXISTS (SELECT 1 FROM hotel_source_links l WHERE l.hotel_id = h.id AND l.raw ? 'exclude')"""
Hotel = tuple[Any, str, float, float, str | None, list[str] | None, str | None]
Finder = Callable[[Hotel], list[Photo]]


def _website(shared: set[str]) -> Finder:
    def find(h: Hotel) -> list[Photo]:
        site = h[4]
        return [] if not site or chain_root(site, shared) else site_images.photos(site, h[1])

    return find


def _ostrovok(h: Hotel) -> list[Photo]:
    return ostrovok.photos(h[1], h[6])


def _openverse(h: Hotel) -> list[Photo]:
    time.sleep(openverse.PAUSE_S)  # анонимный лимит Openverse
    return openverse.search(" ".join([*sorted(name_tokens(h[1])), "hotel", "barcelona"]))


def _flickr(key: str) -> Finder:
    def find(h: Hotel) -> list[Photo]:
        return flickr.search(key, " ".join(sorted(name_tokens(h[1]))), h[2], h[3])

    return find


def _collect(name: str, finder: Finder, hotels: list[Hotel], workers: int) -> tuple[dict[Any, list[Photo]], int]:
    def run(h: Hotel) -> tuple[Any, list[Photo] | None]:
        try:
            return h[0], pick(finder(h), h[1], h[2], h[3], limit=PER_SOURCE[name])
        except SourceUnavailable as exc:
            log.warning("media_extra_unavailable", source=name, hotel=h[1], error=str(exc)[:200])
            return h[0], None

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(run, hotels))
    return {hid: photos for hid, photos in results if photos}, sum(photos is None for _, photos in results)


def _rows(hotels: list[Hotel], found: dict[str, dict[Any, list[Photo]]]) -> list[tuple[Any, ...]]:
    rows = []
    for h in hotels:
        seen = set(h[5] or [])
        for name, source in SOURCE.items():
            for p in found.get(name, {}).get(h[0], []):
                if p.url not in seen:
                    seen.add(p.url)
                    rows.append((h[0], p.url, p.thumb_url, source, p.license, p.author, p.title))
    return rows


def _replace_where(keep: dict[str, list[Any]]) -> tuple[str, list[Any]]:
    """Отель, у которого источник не дал фото (сбой или пусто), сохраняет прежние строки источника:
    transient-ответ сайта (429, JS-оболочка вместо страницы) не должен стирать уже собранные снимки."""
    clauses, params = [], []
    for name, ids in keep.items():
        if ids:
            clauses.append("(source = %s AND hotel_id = ANY(%s))")
            params += [SOURCE[name], ids]
    if not clauses:
        return "source = ANY(%s)", []
    return f"source = ANY(%s) AND NOT ({' OR '.join(clauses)})", params


def _finders(s: Settings, shared: set[str]) -> dict[str, tuple[Finder, int]]:
    """Источники и число потоков; MEDIA_EXTRA_SOURCES сужает прогон (website — без 15 минут пауз Openverse)."""
    finders: dict[str, tuple[Finder, int]] = {
        "ostrovok": (_ostrovok, 2),
        "website": (_website(shared), 6),
        "openverse": (_openverse, 1),
    }
    if s.flickr_api_key:
        finders["flickr"] = (_flickr(s.flickr_api_key), 4)
    return {name: f for name, f in finders.items() if name in s.media_extra_sources}


def media_extra(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        shared = shared_domains(w for (w,) in conn.execute("SELECT website FROM hotels"))
        finders = _finders(s, shared)
        # фото источников, которые не перезаливаются (Commons и пр.), занимают место в лимите отеля
        hotels: list[Hotel] = conn.execute(HOTELS_SQL, ([SOURCE[n] for n in finders],)).fetchall()
        found: dict[str, dict[Any, list[Photo]]] = {}
        keep: dict[str, list[Any]] = {}
        for name, (finder, workers) in finders.items():
            photos, unavailable = _collect(name, finder, hotels, workers)
            if unavailable > len(hotels) * MAX_FAILED_SHARE:  # источник лёг — старые строки лучше пустых
                log.warning("media_extra_source_skipped", source=name, failed=unavailable, hotels=len(hotels))
                continue
            found[name] = photos
            # сбой или «нет фото» — старые строки источника у отеля не трогаем (JS-оболочку от пустой
            # страницы не отличить, а снятые фото остаются правдой об этом отеле)
            keep[name] = [h[0] for h in hotels if h[0] not in photos]
        rows = _rows(hotels, found)
        sources = [SOURCE[n] for n in found]
        where, params = _replace_where(keep)
        db.replace_rows(conn, "hotel_media", COLUMNS, rows, where, (sources, *params))
        db.set_source_version(conn, "hotel_media_extra", datetime.date.today().isoformat(),
                              {"rows": len(rows), "sources": sources})  # fmt: skip
        conn.commit()
    log.info("media_extra_loaded", rows=len(rows), hotels_with_new=len({r[0] for r in rows}), sources=sources)
