"""Контекст юнита: точка, азимут фасада, этажи — из units / hotels / buildings."""

import uuid
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_mcp.domain.model import Facade, ToolFailure, UnitContext

DEFAULT_FLOORS = 7  # ponytail: этажность неизвестна → считаем 7 этажей (типичный Эшампле) и помечаем floors_assumed
STOREY_M = 3.2
SYNTHETIC = (("N", 0.0), ("E", 90.0), ("S", 180.0), ("W", 270.0))

UNIT_SQL = text(
    """
SELECT u.id, u.hotel_id, u.level, u.facade_side, u.azimuth_deg, u.floor_from, u.floor_to,
       ST_X(ST_Centroid(COALESCE(u.geom, h.geom))) AS x, ST_Y(ST_Centroid(COALESCE(u.geom, h.geom))) AS y,
       ST_X(h.geom) AS hx, ST_Y(h.geom) AS hy, h.lat, h.lon, h.name, h.website, h.building_ref, h.osm_id, h.address,
       (SELECT count(*) FROM hotels h2
         WHERE split_part(regexp_replace(lower(h2.website), '^https?://(www\\.)?', ''), '/', 1)
             = split_part(regexp_replace(lower(h.website), '^https?://(www\\.)?', ''), '/', 1)) AS website_hotels
FROM units u JOIN hotels h ON h.id = u.hotel_id WHERE u.id = :id
"""
)
FACADES_SQL = text(
    """
SELECT id, facade_side, azimuth_deg, ST_X(ST_Centroid(geom)) AS x, ST_Y(ST_Centroid(geom)) AS y
FROM units WHERE hotel_id = :h AND level = 'facade' AND azimuth_deg IS NOT NULL AND geom IS NOT NULL
ORDER BY facade_side
"""
)
BUILDING_SQL = text(
    "SELECT floors_above, height_m FROM buildings WHERE ref = :ref ORDER BY (source = 'catastro') DESC, id LIMIT 1"
)


def parse_uuid(value: Any) -> str:
    try:
        return str(uuid.UUID(str(value)))
    except ValueError as exc:
        raise ToolFailure("invalid_input", f"unit_id: ожидается UUID, получено {value!r}") from exc


def floors_for(row: Any, building: Any) -> tuple[tuple[int, ...], bool]:
    """(номера этажей, этажность предположена). Этаж 0 — planta baja."""
    if row.floor_from is not None:
        return tuple(range(row.floor_from, (row.floor_to if row.floor_to is not None else row.floor_from) + 1)), False
    if building is not None and building.floors_above:
        return tuple(range(building.floors_above)), False
    if building is not None and building.height_m:
        return tuple(range(max(1, round(building.height_m / STOREY_M)))), False
    return tuple(range(DEFAULT_FLOORS)), True


async def load_unit(conn: AsyncConnection, unit_id: str) -> UnitContext:
    uid = parse_uuid(unit_id)
    row = (await conn.execute(UNIT_SQL, {"id": uid})).first()
    if row is None:
        raise ToolFailure("not_found", f"юнит {uid} не найден")
    building = (await conn.execute(BUILDING_SQL, {"ref": row.building_ref})).first() if row.building_ref else None
    floors, assumed = floors_for(row, building)
    synthetic = False
    if row.azimuth_deg is not None:
        facades: tuple[Facade, ...] = (Facade(uid, row.x, row.y, float(row.azimuth_deg), row.facade_side),)
    else:
        rows = (await conn.execute(FACADES_SQL, {"h": str(row.hotel_id)})).all()
        facades = tuple(Facade(str(r.id), r.x, r.y, float(r.azimuth_deg), r.facade_side) for r in rows)
        if not facades:  # фасадов в БД нет — четыре стороны света от точки отеля
            synthetic = True
            facades = tuple(Facade(uid, row.hx, row.hy, az, side) for side, az in SYNTHETIC)
    extra = {
        "name": row.name,
        "website": row.website,
        "website_hotels": int(row.website_hotels or 0),  # >1 — домен сайта общий у нескольких отелей (сеть)
        "osm_id": row.osm_id,
        "address": row.address,
        "building_ref": row.building_ref,
        "floors_assumed": assumed,
    }
    return UnitContext(
        uid, str(row.hotel_id), row.level, row.x, row.y, row.lat, row.lon, floors, facades, synthetic, extra
    )
