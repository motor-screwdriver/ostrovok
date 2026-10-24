"""Этапы зданий и юнитов (hotel + facade)."""

import uuid
from typing import Any

import psycopg
import shapely
import structlog
from shapely.prepared import prep

from odin_data.bootstrap import Settings
from odin_data.domain.facades import SIDE_LABELS_RU, facade_sides
from odin_data.infrastructure import catastro, db
from odin_data.infrastructure.http import download
from odin_data.interface import building_floors

log = structlog.get_logger()
COLUMNS = ("source", "ref", "floors_above", "year_built", "height_m", "condition", "geom")
NS = uuid.UUID("6f0f3a52-8d2e-4b8e-9a51-0d1b5e0a0002")
DEFAULT_FLOORS = 5
CATASTRO_LINK_M = (
    40  # точка отеля из реестра/OSM бывает у входа на улице: здание ищем в радиусе, но содержащее — первым
)


def buildings(s: Settings) -> None:
    zip_path = download(catastro.URL, s.cache_dir / "catastro" / f"{catastro.NAME}.zip")
    folder = catastro.unpack(zip_path, s.cache_dir / "catastro" / "x")
    with db.connect(s.database_url) as conn:
        mask = db.hotel_buffers_wkb(conn, s.buffer_m)
        if mask is None:
            raise SystemExit("нет отелей: сначала этап hotels")
        pm = prep(mask)
        rows = [b for b in catastro.read_buildings(folder, mask.bounds) if pm.intersects(b.geom)]
        db.replace_rows(
            conn, "buildings", COLUMNS,
            [("catastro", b.ref, b.floors_above, b.year_built, None, b.condition, db.ewkb(b.geom)) for b in rows],
            "source = 'catastro'",
        )  # fmt: skip
        _osm_buildings(conn, mask)
        _link_hotels(conn)
        fixed = building_floors.reconcile(conn, catastro.read_parts(folder, mask.bounds))
        db.set_source_version(
            conn, "catastro_buildings", catastro.metadata_date(folder), {"municipality": "08900", "rows": len(rows)}
        )
        conn.commit()
    log.info("buildings_loaded", catastro=len(rows), floors_reconciled=fixed)


def _osm_buildings(conn: psycopg.Connection[Any], mask: Any) -> None:
    conn.execute("DELETE FROM buildings WHERE source = 'osm'")
    conn.execute(
        r"""INSERT INTO buildings (source, ref, floors_above, height_m, geom)
        SELECT 'osm', osm_type || '/' || osm_id,
               CASE WHEN tags->>'building:levels' ~ '^\d+(\.\d+)?$' THEN round((tags->>'building:levels')::numeric)::int END,
               CASE WHEN tags->>'height' ~ '^\d+(\.\d+)?$' THEN (tags->>'height')::float END,
               ST_Multi(ST_CollectionExtract(ST_MakeValid(geom), 3))
        FROM osm_features
        WHERE kind = 'building' AND GeometryType(geom) IN ('POLYGON', 'MULTIPOLYGON')
          AND (tags ? 'building:levels' OR tags ? 'height')
          AND ST_Intersects(geom, ST_GeomFromEWKB(decode(%s, 'hex')))
        ON CONFLICT (source, ref) DO NOTHING""",  # noqa: E501
        (db.ewkb(mask),),
    )


def _link_hotels(conn: psycopg.Connection[Any]) -> None:
    """building_ref: Catastro-здание с точкой отеля, иначе ближайшее в CATASTRO_LINK_M, иначе OSM-здание."""
    conn.execute(
        """UPDATE hotels h SET building_ref = (
             SELECT b.ref FROM buildings b
             WHERE ST_DWithin(b.geom, h.geom, CASE WHEN b.source = 'catastro' THEN %s ELSE 0 END)
             ORDER BY (b.source = 'catastro') DESC, ST_Distance(b.geom, h.geom) LIMIT 1)""",
        (CATASTRO_LINK_M,),
    )


def _floors(row: tuple[Any, ...]) -> int:
    floors, height = row
    if floors:
        return int(floors)
    return round(height / 3.2) if height else DEFAULT_FLOORS


def units(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        hotels = conn.execute(
            """SELECT h.id, ST_AsBinary(h.geom), b.floors_above, b.height_m, ST_AsBinary(b.geom)
               FROM hotels h LEFT JOIN buildings b ON b.ref = h.building_ref"""
        ).fetchall()
        n_fac = 0
        for hid, hgeom, fl, ht, bgeom in hotels:
            floors = _floors((fl, ht))
            rows = [_row(hid, "hotel", None, None, "весь отель", 0, floors - 1, shapely.from_wkb(hgeom))]
            if bgeom:
                rows += _facades(hid, shapely.from_wkb(bgeom), shapely.from_wkb(hgeom), floors)
            n_fac += len(rows) - 1
            _write(conn, hid, rows)
        conn.commit()
    log.info("units_loaded", hotels=len(hotels), facades=n_fac)


def _row(
    hid: Any, level: str, side: str | None, az: float | None, label: str, lo: int, hi: int, geom: Any
) -> tuple[Any, ...]:
    uid = uuid.uuid5(NS, f"{hid}:{level}:{side or ''}")
    return (uid, hid, level, side, az, lo, hi, label, db.ewkb(geom))


def _facades(hid: Any, bgeom: Any, hpt: Any, floors: int) -> list[tuple[Any, ...]]:
    poly = next((p for p in bgeom.geoms if p.contains(hpt)), None) or max(bgeom.geoms, key=lambda p: p.area)
    out = []
    for f in facade_sides(list(poly.exterior.coords)):
        out.append(
            _row(hid, "facade", f.side, f.azimuth_deg, SIDE_LABELS_RU[f.side], 0, floors - 1, shapely.Point(f.anchor))
        )
    return out


def _write(conn: psycopg.Connection[Any], hid: Any, rows: list[tuple[Any, ...]]) -> None:
    conn.execute(
        "DELETE FROM units WHERE hotel_id = %s AND level IN ('hotel', 'facade') AND NOT (id = ANY(%s))",
        (hid, [r[0] for r in rows]),
    )
    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO units (id, hotel_id, level, facade_side, azimuth_deg, floor_from, floor_to, label, geom)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s, ST_GeomFromEWKB(decode(%s, 'hex')))
               ON CONFLICT (id) DO UPDATE SET facade_side=EXCLUDED.facade_side, azimuth_deg=EXCLUDED.azimuth_deg,
                 floor_from=EXCLUDED.floor_from, floor_to=EXCLUDED.floor_to, label=EXCLUDED.label,
                 geom=EXCLUDED.geom""",
            rows,
        )
