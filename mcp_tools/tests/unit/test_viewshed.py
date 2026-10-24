"""Видимость на синтетическом DSM 50×50 (пиксель 10 м): море на севере, стена 30 м поперёк."""

import numpy as np
from hypothesis import given, settings
from hypothesis import strategies as st

from odin_mcp.domain.geometry import sector_azimuths
from odin_mcp.domain.viewshed import Surface, cast_rays, horizon_deg, landmark_fraction, target_visible

RES = 10.0


def make_surface(wall_h: float | None = 30.0) -> Surface:
    h = np.zeros((50, 50), dtype=np.float32)
    sea = np.zeros((50, 50), dtype=bool)
    sea[:10, :] = True  # y > 400 — море
    h[:10, :] = np.nan  # у моря в DSM нет высоты
    h[29:31, :] = np.nan if wall_h is None else wall_h  # стена на y ≈ 190–210
    return Surface(heights=h, x0=0.0, y0=500.0, res=RES, sea=sea)


def sea_share(s: Surface, x: float, y: float, eye_z: float, center: float = 0.0) -> float:
    p = cast_rays(s, x, y, sector_azimuths(center, 60.0), max_dist=5000.0)
    return float(target_visible(p, eye_z, p.sea).mean())


def test_visibility_wall_blocks_low_floor_no_sea():
    assert sea_share(make_surface(), 250.0, 100.0, eye_z=1.5) == 0.0


def test_visibility_floor_above_wall_sees_sea():
    assert sea_share(make_surface(), 250.0, 100.0, eye_z=1.5 + 3.2 * 20) > 0.5


def test_visibility_nodata_wall_does_not_block():
    assert sea_share(make_surface(wall_h=None), 250.0, 100.0, eye_z=1.5) > 0.5


def test_visibility_rays_leaving_raster_edge_count_as_not_visible():
    # у южного края, смотрим на юг — лучи сразу уходят за растр
    assert sea_share(make_surface(), 250.0, 5.0, eye_z=100.0, center=180.0) == 0.0


def test_visibility_point_in_sea_sees_sea_everywhere():
    assert sea_share(make_surface(), 250.0, 450.0, eye_z=1.5) == 1.0


def test_horizon_open_sea_is_below_zero_and_wall_is_above():
    s = make_surface()
    p = cast_rays(s, 250.0, 100.0, [0.0, 180.0])
    north, south = horizon_deg(p, 1.5)
    assert north > 5.0  # стена 30 м в ~95 м
    assert south == -90.0 or south < 0.0


def test_landmark_fraction_hidden_behind_wall_and_visible_from_above():
    s = make_surface()
    p = cast_rays(s, 250.0, 100.0, [0.0], max_dist=380.0)
    assert landmark_fraction(p, 1.5, distance=380.0, top=40.0, base=0.0) == 0.0
    assert landmark_fraction(p, 80.0, distance=380.0, top=40.0, base=0.0) == 1.0


def test_ground_at_uses_street_minimum_in_front_of_facade():
    h = np.full((50, 50), 20.0, dtype=np.float32)
    h[:, 25:] = 3.0  # к востоку — улица на высоте 3 м
    s = Surface(heights=h, x0=0.0, y0=500.0, res=RES)
    assert s.ground_at(249.0, 250.0, 90.0) == 3.0


@settings(max_examples=60, deadline=None)
@given(
    heights=st.lists(st.floats(0, 60), min_size=400, max_size=400),
    sea_rows=st.integers(0, 10),
    az=st.floats(0, 359),
    floor=st.integers(0, 15),
)
def test_visibility_never_decreases_with_floor(heights, sea_rows, az, floor):
    h = np.array(heights, dtype=np.float32).reshape(20, 20)
    sea = np.zeros((20, 20), dtype=bool)
    sea[:sea_rows, :] = True
    s = Surface(heights=h, x0=0.0, y0=200.0, res=RES, sea=sea)
    p = cast_rays(s, 100.0, 100.0, sector_azimuths(az, 60.0), max_dist=300.0)
    low = target_visible(p, 1.5 + 3.2 * floor, p.sea)
    high = target_visible(p, 1.5 + 3.2 * (floor + 1), p.sea)
    assert np.all(high | ~low)  # всё, что видно ниже, видно и выше
