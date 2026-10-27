"""Этап media: фото Wikimedia Commons, проверенные по имени отеля и геометке (бонус; сбой источника не фатален)."""

import datetime
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import structlog

from odin_data.bootstrap import Settings
from odin_data.domain.media_match import Photo, name_tokens, nearest, pick
from odin_data.infrastructure import commons, db
from odin_data.infrastructure.http import SourceUnavailable

log = structlog.get_logger()
COLUMNS = ("hotel_id", "url", "thumb_url", "source", "license", "author", "title")
#: Потолок рилса — до 10 фото на отель (maxItems в контракте Reel.photos); видео считаются отдельно.
PICK_LIMIT = 10
MAX_FAILED_SHARE = 0.2
QID = re.compile(r"^Q\d+$")
#: Радиусы поиска вида рядом: сначала у входа, потом квартал; дальше 1 км — уже не «вид отеля».
NEARBY_RADII_M = (150, 400, 1000)
NEARBY_LIMIT = 3


def media(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        hotels = conn.execute(
            """SELECT h.id, h.name, h.lat, h.lon,
                      (SELECT raw->'tags'->>'wikidata' FROM hotel_source_links WHERE hotel_id = h.id AND source = 'osm'
                       LIMIT 1) FROM hotels h"""
        ).fetchall()
        rows, failed = [], 0
        with ThreadPoolExecutor(max_workers=4) as pool:
            for hid, photos, ok in pool.map(_photos, hotels):
                failed += not ok
                rows += [(hid, p.url, p.thumb_url, "wikimedia_commons", p.license, p.author, p.title) for p in photos]
        if failed > len(hotels) * MAX_FAILED_SHARE:  # Commons лежит — старые фото лучше пустой таблицы
            log.warning("media_skipped", failed=failed, hotels=len(hotels))
            return
        db.replace_rows(conn, "hotel_media", COLUMNS, rows, "source = 'wikimedia_commons'")
        db.set_source_version(conn, "wikimedia_commons", datetime.date.today().isoformat(),
                              {"rows": len(rows), "hotels": len({r[0] for r in rows})})  # fmt: skip
        conn.commit()
    log.info("media_loaded", rows=len(rows), hotels_with_photo=len({r[0] for r in rows}))


def candidates(name: str, lat: float, lon: float, qid: str | None) -> list[Photo]:
    out = commons.nearby(lat, lon)
    if qid and QID.match(qid):
        out += commons.wikidata_photos(qid)
    query = " ".join(sorted(name_tokens(name)))
    if query:
        out += commons.search(f"{query} hotel")
    return out


def _photos(hotel: tuple[Any, str, float, float, str | None]) -> tuple[Any, list[Photo], bool]:
    hid, name, lat, lon, qid = hotel
    try:
        return hid, pick(candidates(name, lat, lon, qid), name, lat, lon, limit=PICK_LIMIT), True
    except SourceUnavailable as exc:
        log.warning("media_unavailable", hotel=name, error=str(exc))
        return hid, [], False


def media_nearby(s: Settings) -> None:
    """Отелям без единого фото — ближайшие геофото Commons (вид улицы у отеля), источник wikimedia_nearby."""
    with db.connect(s.database_url) as conn:
        bare = conn.execute(
            """SELECT h.id, h.lat, h.lon FROM hotels h WHERE NOT EXISTS (SELECT 1 FROM hotel_media m
                 WHERE m.hotel_id = h.id AND m.thumb_url IS NOT NULL AND m.source <> 'wikimedia_nearby')"""
        ).fetchall()
        rows = []
        with ThreadPoolExecutor(max_workers=2) as pool:  # больше — 429 от Commons
            for hid, photos in pool.map(_nearest, bare):
                rows += [(hid, p.url, p.thumb_url, "wikimedia_nearby", p.license, p.author, p.title) for p in photos]
        db.replace_rows(conn, "hotel_media", COLUMNS, rows, "source = 'wikimedia_nearby'")
        conn.commit()
    log.info("media_nearby_loaded", bare=len(bare), hotels_with_photo=len({r[0] for r in rows}), rows=len(rows))


def _nearest(hotel: tuple[Any, float, float]) -> tuple[Any, list[Photo]]:
    hid, lat, lon = hotel
    for radius in NEARBY_RADII_M:
        try:
            if found := nearest(commons.nearby(lat, lon, radius, limit=30), lat, lon, NEARBY_LIMIT):
                return hid, found
        except SourceUnavailable as exc:
            log.warning("media_nearby_unavailable", hotel=hid, error=str(exc))
    return hid, []
