"""Запись отелей и ссылок на источники (идемпотентно: id = uuid5 от ключа источника)."""

from typing import Any

import psycopg
from shapely.geometry import Point

from odin_data.application.hotels import MergedHotel
from odin_data.infrastructure import db
from odin_data.infrastructure.geo import utm_to_lonlat

UPSERT = """
INSERT INTO hotels (id, name, lat, lon, geom, region, osm_id, address, website, district_code)
VALUES (%s, %s, %s, %s, ST_GeomFromEWKB(decode(%s, 'hex')), 'barcelona', %s, %s, %s, %s)
ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name, lat = EXCLUDED.lat, lon = EXCLUDED.lon, geom = EXCLUDED.geom,
  osm_id = EXCLUDED.osm_id, address = EXCLUDED.address, website = EXCLUDED.website,
  district_code = EXCLUDED.district_code
"""
LINK_COLUMNS = ("hotel_id", "source", "source_id", "name", "distance_m", "match_score", "raw")


def existing_ids(conn: psycopg.Connection[Any]) -> set[str]:
    return {str(r[0]) for r in conn.execute("SELECT id FROM hotels").fetchall()}


def _hotel_row(h: MergedHotel, district: str | None) -> tuple[Any, ...]:
    m = h.master
    assert m.x is not None and m.y is not None
    lon, lat = utm_to_lonlat(m.x, m.y)
    osm, ovt = h.link("osm"), h.link("overture")
    osm_tags: dict[str, str] = osm.raw.get("tags", {}) if osm else {}
    address = m.raw.get("address") or " ".join(
        v for v in (osm_tags.get("addr:street"), osm_tags.get("addr:housenumber")) if v
    )
    website = m.raw.get("website") or osm_tags.get("website") or (ovt.raw.get("website") if ovt else None)
    return (h.hotel_id, m.name, lat, lon, db.ewkb(Point(m.x, m.y)), osm.source_id if osm else None,
            address or None, website, district)  # fmt: skip


def write_hotels(conn: psycopg.Connection[Any], hotels: list[MergedHotel], districts: dict[str, str | None]) -> int:
    with conn.cursor() as cur:
        cur.executemany(UPSERT, [_hotel_row(h, districts.get(h.key)) for h in hotels])
    ids = [h.hotel_id for h in hotels]
    links: list[tuple[Any, ...]] = []
    for h in hotels:
        links.append((h.hotel_id, h.master.source, h.master.source_id, h.master.name, 0.0, 1.0, db.jdump(h.master.raw)))
        for m in h.links:
            c = m.candidate
            links.append((h.hotel_id, c.source, c.source_id, c.name, m.distance_m, m.score, db.jdump(c.raw)))
    src_ids = [row[2] for row in links]
    where = "hotel_id = ANY(%s) OR source_id = ANY(%s)"
    db.replace_rows(conn, "hotel_source_links", LINK_COLUMNS, links, where, (ids, src_ids))
    return len(hotels)
