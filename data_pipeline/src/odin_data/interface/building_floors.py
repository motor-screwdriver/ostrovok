"""Сверка этажности Catastro (участок) с частями рядом с отелем и этажами OSM -> buildings.floors_above."""

from typing import Any

import psycopg
import shapely
import structlog
from shapely.strtree import STRtree

from odin_data.domain.floors import NEAR_M, reconcile_floors
from odin_data.infrastructure import catastro

log = structlog.get_logger()
OSM_LEVELS_M = 25.0


def _osm_levels(conn: psycopg.Connection[Any], hotel_id: Any) -> list[int]:
    rows = conn.execute(
        """SELECT b.floors_above FROM hotels h JOIN buildings b ON b.source = 'osm' AND b.floors_above IS NOT NULL
           AND ST_DWithin(b.geom, h.geom, %s) WHERE h.id = %s""",
        (OSM_LEVELS_M, hotel_id),
    ).fetchall()
    return [int(r[0]) for r in rows]


def reconcile(conn: psycopg.Connection[Any], parts: list[catastro.Part]) -> int:
    """Возвращает число исправленных зданий. Идемпотентно: считает от частей Catastro, не от текущих значений."""
    tree = STRtree([p.geom for p in parts])
    by_ref: dict[str, list[int]] = {}
    for p in parts:
        by_ref.setdefault(p.ref, []).append(p.floors)
    hotels = conn.execute(
        """SELECT h.id, h.building_ref, ST_AsBinary(h.geom), b.floors_above
           FROM hotels h JOIN buildings b ON b.ref = h.building_ref AND b.source = 'catastro'"""
    ).fetchall()
    fixed = 0
    for hid, ref, hgeom, _ in hotels:
        pt = shapely.from_wkb(hgeom)
        own = by_ref.get(ref, [])
        near = [parts[i].floors for i in tree.query(pt, predicate="dwithin", distance=NEAR_M) if parts[i].ref == ref]
        new = reconcile_floors(max(own, default=None), max(near, default=None), _osm_levels(conn, hid))
        if new is not None and own and new != max(own):
            conn.execute("UPDATE buildings SET floors_above = %s WHERE source = 'catastro' AND ref = %s", (new, ref))
            fixed += 1
            log.info("floors_reconciled", ref=ref, parcel=max(own), now=new)
    return fixed
