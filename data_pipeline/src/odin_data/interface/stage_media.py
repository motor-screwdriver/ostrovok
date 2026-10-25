"""Этап media: фото Wikimedia Commons, проверенные по имени отеля и геометке (бонус; сбой источника не фатален)."""

import datetime
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import structlog

from odin_data.bootstrap import Settings
from odin_data.domain.media_match import Photo, name_tokens, pick
from odin_data.infrastructure import commons, db
from odin_data.infrastructure.http import SourceUnavailable

log = structlog.get_logger()
COLUMNS = ("hotel_id", "url", "thumb_url", "source", "license", "author", "title")
#: Потолок рилса — до 10 фото на отель (maxItems в контракте Reel.photos); видео считаются отдельно.
PICK_LIMIT = 10
MAX_FAILED_SHARE = 0.2
QID = re.compile(r"^Q\d+$")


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
