"""Инварианты гео-математики: расстояние неотрицательно и симметрично, разность азимутов в (-180, 180]."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from odin_mcp.domain.geometry import angle_diff, bearing_deg
from odin_mcp.domain.parse_env import flat_distance_m

lat = st.floats(41.2, 41.6)
lon = st.floats(1.9, 2.4)


@given(lat, lon, lat, lon)
def test_flat_distance_is_non_negative_and_symmetric(a, b, c, d) -> None:
    assert flat_distance_m(a, b, c, d) >= 0
    assert flat_distance_m(a, b, c, d) == pytest.approx(flat_distance_m(c, d, a, b), rel=1e-6, abs=1e-6)


@given(lat, lon)
def test_flat_distance_to_itself_is_zero(a, b) -> None:
    assert flat_distance_m(a, b, a, b) == 0


def test_flat_distance_one_hundredth_degree_north_is_about_1_1_km() -> None:
    assert flat_distance_m(41.38, 2.17, 41.39, 2.17) == pytest.approx(1113, abs=5)


@given(st.floats(-720, 720), st.floats(-720, 720))
def test_angle_diff_is_in_half_open_interval_and_matches_modulo(a, b) -> None:
    d = angle_diff(a, b)

    assert -180 < d <= 180 or d == pytest.approx(-180)
    assert ((a - b - d) / 360) == pytest.approx(round((a - b - d) / 360), abs=1e-6)


@given(st.floats(-1000, 1000).filter(lambda x: abs(x) > 1e-9), st.floats(-1000, 1000))
def test_bearing_is_within_zero_to_360(dx, dy) -> None:
    assert 0 <= bearing_deg(dx, dy) < 360


def test_bearing_tiny_negative_dx_stays_below_360() -> None:
    assert bearing_deg(-1e-61, 1.0) < 360
