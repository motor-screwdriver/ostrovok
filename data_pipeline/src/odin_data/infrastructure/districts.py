"""Районы (districtes, "d:NN") и кварталы (barris, "b:NNN") Барселоны из Open Data BCN."""

import csv
import io
from pathlib import Path
from typing import Any

import psycopg
import shapely
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry

from odin_data.infrastructure import bcn, db

PACKAGE = "20170706-districtes-barris"
COLUMNS = ("code", "kind", "name", "parent_code", "geom")


def _multi(geom: BaseGeometry) -> MultiPolygon:
    return MultiPolygon([geom]) if isinstance(geom, Polygon) else geom


def parse_districts(districtes_csv: str, barris_csv: str) -> list[tuple[str, str, str, str | None, BaseGeometry]]:
    """Геометрия берётся из колонки geometria_etrs89 (WKT, уже EPSG:25831)."""
    rows: list[tuple[str, str, str, str | None, BaseGeometry]] = []
    for r in csv.DictReader(io.StringIO(districtes_csv)):
        code = f"d:{int(r['Codi_Districte']):02d}"
        rows.append((code, "district", r["nom_districte"], None, _multi(shapely.from_wkt(r["geometria_etrs89"]))))
    for r in csv.DictReader(io.StringIO(barris_csv)):
        parent = f"d:{int(r['codi_districte']):02d}"
        code = f"b:{int(r['codi_barri']):03d}"
        rows.append((code, "neighbourhood", r["nom_barri"], parent, _multi(shapely.from_wkt(r["geometria_etrs89"]))))
    return rows


def load_districts(conn: psycopg.Connection[Any], cache: Path) -> tuple[list[tuple[str, BaseGeometry]], str]:
    d_path, pkg = bcn.resource(PACKAGE, r"Districtes\.csv$", cache, ".csv")
    b_path, _ = bcn.resource(PACKAGE, r"Barris\.csv$", cache, ".csv")
    rows = parse_districts(d_path.read_text(encoding="utf-8-sig"), b_path.read_text(encoding="utf-8-sig"))
    db.replace_rows(conn, "districts", COLUMNS, [(c, k, n, p, db.ewkb(g)) for c, k, n, p, g in rows])
    return [(c, g) for c, k, _, _, g in rows if k == "district"], bcn.version_of(pkg)
