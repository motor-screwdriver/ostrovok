"""Полигон моря из береговой линии OSM (вода справа от направления линии) -> osm_features kind=sea."""

from typing import Any

import psycopg
import shapely
from shapely.geometry import LineString, Point, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import polygonize, unary_union

from odin_data.infrastructure import db


def _is_right_of(lines: list[LineString], pt: Point) -> bool:
    """Точка справа от ближайшего отрезка береговой линии -> море (правило OSM natural=coastline)."""
    line = min(lines, key=lambda ln: ln.distance(pt))
    d = line.project(pt)
    a, b = line.interpolate(max(d - 0.5, 0)), line.interpolate(min(d + 0.5, line.length))
    cross = (b.x - a.x) * (pt.y - a.y) - (b.y - a.y) * (pt.x - a.x)
    return bool(cross < 0)


def sea_polygon(coastlines: list[LineString], bounds: tuple[float, float, float, float]) -> BaseGeometry | None:
    frame = box(*bounds)
    clipped = [g for g in (c.intersection(frame) for c in coastlines) if not g.is_empty]
    lines = [p for g in clipped for p in getattr(g, "geoms", [g]) if p.geom_type == "LineString"]
    if not lines:
        return None
    faces = list(polygonize(unary_union([*lines, frame.exterior])))
    sea = [f for f in faces if _is_right_of(lines, f.representative_point())]
    return unary_union(sea) if sea else None


def build_sea(conn: psycopg.Connection[Any], bounds: tuple[float, float, float, float]) -> float:
    """Пересобирает kind=sea; возвращает площадь моря в км2 (0 — береговой линии нет)."""
    rows = conn.execute("SELECT ST_AsBinary(geom) FROM osm_features WHERE kind = 'coastline'").fetchall()
    coast = [g for r in rows for g in getattr(shapely.from_wkb(r[0]), "geoms", [shapely.from_wkb(r[0])])]
    conn.execute("DELETE FROM osm_features WHERE kind = 'sea'")
    sea = sea_polygon(coast, bounds)
    if sea is None:
        return 0.0
    conn.execute(
        "INSERT INTO osm_features (osm_type, osm_id, kind, name, tags, geom) "
        "VALUES ('derived', 0, 'sea', 'Mar Mediterrània', %s, ST_GeomFromEWKB(decode(%s, 'hex')))",
        (db.jdump({"derived_from": "natural=coastline"}), db.ewkb(sea)),
    )
    # «Пляж» дальше 300 м от моря — песчаная площадка в парке, а не морской пляж (иначе walk_to_beach врёт)
    conn.execute(
        "UPDATE osm_features b SET kind = 'sand' WHERE b.kind = 'beach' AND NOT EXISTS "
        "(SELECT 1 FROM osm_features s WHERE s.kind = 'sea' AND ST_DWithin(b.geom, s.geom, 300))"
    )
    return float(sea.area / 1e6)
