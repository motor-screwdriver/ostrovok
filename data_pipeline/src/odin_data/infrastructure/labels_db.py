"""Сбор labels.csv из БД: шум, Catastro, реестр (те же источники) + оценки + синтетика; у строки — origin."""

import csv
from pathlib import Path
from typing import Any

import psycopg
import shapely
from shapely.ops import nearest_points

from odin_data.domain import labels as lb

COLUMNS = ("hotel_id", "unit", "feature_code", "true_value", "label_source", "needs_human_check", "origin")
NOISE_SNAP_M = 30.0


def _sea(conn: psycopg.Connection[Any]) -> Any:
    row = conn.execute("SELECT ST_AsBinary(geom) FROM osm_features WHERE kind = 'sea' LIMIT 1").fetchone()
    return shapely.from_wkb(row[0]) if row else None


def _beaches(conn: psycopg.Connection[Any]) -> Any:
    rows = conn.execute("SELECT ST_AsBinary(geom) FROM osm_features WHERE kind = 'beach'").fetchall()
    return shapely.union_all([shapely.from_wkb(r[0]) for r in rows]) if rows else None


def _noise_ln(conn: psycopg.Connection[Any], unit_id: Any) -> float | None:
    row = conn.execute(
        """SELECT n.db_value FROM units u JOIN noise_facades n ON n.layer = 'total' AND n.period = 'ln'
           WHERE u.id = %s AND ST_DWithin(n.geom, u.geom, %s) ORDER BY ST_Distance(n.geom, u.geom) LIMIT 1""",
        (unit_id, NOISE_SNAP_M),
    ).fetchone()
    return float(row[0]) if row else None


def _stars(conn: psycopg.Connection[Any], hotel_id: Any) -> int | None:
    row = conn.execute(
        "SELECT (raw->>'stars')::int FROM hotel_source_links WHERE hotel_id = %s AND raw->>'stars' IS NOT NULL "
        "ORDER BY (source = 'tourism_registry') DESC LIMIT 1", (hotel_id,)
    ).fetchone()  # fmt: skip
    return int(row[0]) if row else None


def build_rows(conn: psycopg.Connection[Any]) -> list[tuple[Any, ...]]:
    sea, beaches = _sea(conn), _beaches(conn)
    out: list[tuple[Any, ...]] = []
    hotels = conn.execute(
        "SELECT h.id, ST_AsBinary(h.geom), b.floors_above, b.height_m FROM hotels h "
        "LEFT JOIN buildings b ON b.ref = h.building_ref ORDER BY h.id"
    ).fetchall()
    for hid, hgeom, floors, height in hotels:
        pt = shapely.from_wkb(hgeom)
        if floors or height:
            n, src = (floors, "catastro") if floors else (round(height / 3.2), "osm_height")
            out.append((hid, "hotel", "floors", n, src, False))
        if (stars := _stars(conn, hid)) is not None:
            out.append((hid, "hotel", "stars_official", stars, "tourism_registry", False))
        if beaches is not None:
            dist = pt.distance(beaches)
            out.append((hid, "hotel", "walk_to_beach", lb.walk_minutes(dist), "estimate_straight_line", True))
        out.append(
            (hid, "hotel", "pets_allowed", str(lb.pets_synthetic(str(hid))).lower(), "synthetic_for_simulator", True)
        )
        out += _facade_rows(conn, hid, sea)
    return out


def _facade_rows(conn: psycopg.Connection[Any], hid: Any, sea: Any) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT id, facade_side, azimuth_deg, ST_AsBinary(geom) FROM units WHERE hotel_id = %s AND level = 'facade'",
        (hid,),
    ).fetchall()
    out: list[tuple[Any, ...]] = []
    for uid, side, az, g in rows:
        pt = shapely.from_wkb(g)
        if (q := lb.quiet(_noise_ln(conn, uid))) is not None:
            out.append((hid, side, "quiet_side", str(q).lower(), "bcn_noise_map_2017", False))
        out.append((hid, side, "sunset_view", str(lb.sunset_guess(az)).lower(), "estimate_orientation", True))
        if sea is not None:
            near = nearest_points(pt, sea)[1]
            sea_az = lb.bearing(near.x - pt.x, near.y - pt.y)
            guess = lb.sea_view_guess(az, sea_az, pt.distance(sea))
            out.append((hid, side, "sea_view", str(guess).lower(), "estimate_orientation", True))
    return out


def write_csv(rows: list[tuple[Any, ...]], dest: Path) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        for r in rows:
            truth = str(r[3]).lower() if isinstance(r[3], bool) else r[3]  # eval читает true/false
            w.writerow([str(r[0]), r[1], r[2], truth, r[4], str(r[5]).lower(), lb.origin_of(r[4])])
    return len(rows)
