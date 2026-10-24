import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from odin_data.domain.facades import circular_mean, facade_sides, normal_azimuth, side_of, signed_area

# Квадрат 20x10 м, обход против часовой (CCW): юг, восток, север, запад
RECT_CCW = [(0.0, 0.0), (20.0, 0.0), (20.0, 10.0), (0.0, 10.0), (0.0, 0.0)]


def test_signed_area_ccw_positive_cw_negative() -> None:
    assert signed_area(RECT_CCW) == pytest.approx(200)
    assert signed_area(RECT_CCW[::-1]) == pytest.approx(-200)


@pytest.mark.parametrize(
    ("dx", "dy", "ccw", "expected"),
    [
        (1, 0, True, 180),  # ребро на восток у CCW-контура — нижняя сторона, нормаль на юг
        (0, 1, True, 90),  # ребро на север — правая сторона, нормаль на восток
        (-1, 0, True, 0),
        (0, -1, True, 270),
        (1, 0, False, 0),  # тот же вектор у CW-контура — верхняя сторона, нормаль на север
        (1, 1, True, 135),
    ],
)
def test_normal_azimuth_known_directions_expected(dx: float, dy: float, ccw: bool, expected: float) -> None:
    assert normal_azimuth(dx, dy, ccw) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("azimuth", "side"),
    [(0, "N"), (22.4, "N"), (22.6, "NE"), (90, "E"), (180, "S"), (270, "W"), (337.6, "N"), (359.9, "N"), (-90, "W")],
)
def test_side_of_bucket_boundaries(azimuth: float, side: str) -> None:
    assert side_of(azimuth) == side


def test_facade_sides_rectangle_four_sides_with_outward_anchor() -> None:
    sides = {s.side: s for s in facade_sides(RECT_CCW)}

    assert set(sides) == {"N", "E", "S", "W"}
    assert sides["W"].azimuth_deg == pytest.approx(270)
    assert sides["W"].anchor == pytest.approx((-1.0, 5.0))
    assert sides["S"].anchor == pytest.approx((10.0, -1.0))
    assert sides["N"].length_m == pytest.approx(20)


def test_facade_sides_reversed_vertex_order_same_result() -> None:
    ccw = facade_sides(RECT_CCW)
    cw = facade_sides(RECT_CCW[::-1])

    assert [(s.side, s.azimuth_deg) for s in ccw] == [(s.side, s.azimuth_deg) for s in cw]
    assert [s.anchor for s in ccw] == pytest.approx([s.anchor for s in cw])


def test_facade_sides_short_edges_skipped() -> None:
    ring = [(0.0, 0.0), (20.0, 0.0), (20.0, 3.0), (0.0, 3.0)]  # торцы 3 м < 4 м

    assert [s.side for s in facade_sides(ring)] == ["N", "S"]


@pytest.mark.parametrize("ring", [[], [(0.0, 0.0), (1.0, 1.0)], [(0.0, 0.0), (5.0, 0.0), (10.0, 0.0)]])
def test_facade_sides_degenerate_ring_empty(ring: list[tuple[float, float]]) -> None:
    assert facade_sides(ring) == []


def test_facade_sides_rotated_square_diagonal_sides() -> None:
    d = 10 / math.sqrt(2)
    diamond = [(0.0, -d), (d, 0.0), (0.0, d), (-d, 0.0)]  # CCW, стороны смотрят на SE, NE, NW, SW

    assert sorted(s.side for s in facade_sides(diamond)) == ["NE", "NW", "SE", "SW"]


def test_circular_mean_wraps_around_north() -> None:
    result = circular_mean([350, 10], [1, 1])

    assert min(result, 360 - result) == pytest.approx(0, abs=1e-6)


@given(st.floats(0, 359.99), st.floats(4, 200), st.floats(4, 200))
def test_facade_sides_rotated_rectangle_normals_point_away_from_centroid(rot: float, w: float, h: float) -> None:
    r = math.radians(rot)
    corners = [(0, 0), (w, 0), (w, h), (0, h)]
    ring = [(x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)) for x, y in corners]
    cx, cy = sum(p[0] for p in ring) / 4, sum(p[1] for p in ring) / 4

    for side in facade_sides(ring):
        a = math.radians(side.azimuth_deg)
        to_anchor = (side.anchor[0] - cx, side.anchor[1] - cy)
        assert to_anchor[0] * math.sin(a) + to_anchor[1] * math.cos(a) > 0
