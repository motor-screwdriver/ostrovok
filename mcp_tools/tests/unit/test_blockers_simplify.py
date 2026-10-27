"""Заслоны вида (pick_floor, веер на синтетическом DSM) и упрощение полигона изохроны."""

import math

import numpy as np

from odin_mcp.domain.blockers import pick_floor, sea_blockers
from odin_mcp.domain.geometry import simplify_polygon
from odin_mcp.domain.model import Facade
from odin_mcp.domain.viewshed import Surface

FLOORS = tuple(range(6))


def test_pick_floor_below_threshold_or_top():
    assert pick_floor(FLOORS, 4) == 3
    assert pick_floor(FLOORS, None) == 5
    assert pick_floor(FLOORS, 0) is None  # видно с нулевого этажа — заслонять нечего


def test_sea_blockers_reports_wall_with_height_and_distance():
    h = np.zeros((50, 50), dtype=np.float32)
    sea = np.zeros((50, 50), dtype=bool)
    sea[:10, :] = True
    h[:10, :] = np.nan
    h[29:31, :] = 30.0  # стена y ≈ 190–210 при фасаде в y=100
    s = Surface(heights=h, x0=0.0, y0=500.0, res=10.0, sea=sea)
    f = Facade(unit_id="f", x=250.0, y=100.0, azimuth=0.0, side="N")

    found = sea_blockers(s, f, floor=0)

    assert found and all(b.height_m == 30.0 for b in found)
    centre = min(found, key=lambda b: abs(math.sin(math.radians(b.azimuth_deg))))
    assert 90 <= centre.distance_m <= 110


def _circle(n: int) -> list[list[float]]:
    pts = [
        [2.17 + 0.01 * math.cos(2 * math.pi * i / n), 41.38 + 0.01 * math.sin(2 * math.pi * i / n)] for i in range(n)
    ]
    return [*pts, pts[0]]


def test_simplify_polygon_bounds_vertices_and_rounds():
    out = simplify_polygon({"type": "Polygon", "coordinates": [_circle(800)]})

    assert out is not None
    ring = out["coordinates"][0]  # type: ignore[index]
    assert 4 <= len(ring) <= 150 and ring[0] == ring[-1]
    assert all(round(c, 5) == c for p in ring for c in p)


def test_simplify_multipolygon_total_budget_and_bad_input():
    multi = {"type": "MultiPolygon", "coordinates": [[_circle(500)], [_circle(500)]]}

    out = simplify_polygon(multi)

    assert out is not None and out["type"] == "MultiPolygon"
    assert sum(len(r) for p in out["coordinates"] for r in p) <= 150  # type: ignore[attr-defined]
    assert simplify_polygon({"type": "Point", "coordinates": [0, 0]}) is None
