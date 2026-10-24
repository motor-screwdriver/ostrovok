"""domain.analysis на поверхности 100×100 пикселей по 10 м: море на севере (y > 800), стена 30 м на y≈500."""

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from odin_mcp.domain import analysis
from odin_mcp.domain.landmarks import Landmark
from odin_mcp.domain.model import Facade
from odin_mcp.domain.viewshed import Surface

N = 100
NORTH = Facade("u", 500.0, 300.0, 0.0, "N")  # смотрит на север, стена впереди на y≈500, море с y>800
FLOORS = tuple(range(20))


def surface(wall: float | None = 30.0, sea_rows: int = 20) -> Surface:
    h = np.zeros((N, N), dtype=np.float32)
    sea = np.zeros((N, N), dtype=bool)
    sea[:sea_rows, :] = True
    if wall is not None:
        h[49:51, :] = wall  # y = 1000 - 10*row → строки 49–50 ≈ y 500–510
    return Surface(heights=h, x0=0.0, y0=1000.0, res=10.0, sea=sea)


def test_sea_shares_wall_blocks_low_floors_and_top_floors_see_sea():
    shares = analysis.sea_shares(surface(), NORTH, FLOORS)

    # лучи шире ±45° уходят за боковой край растра (x от 0 до 1000 при 500 м до моря) и не считаются видимыми
    assert shares[0] == 0.0 and shares[-1] == pytest.approx(0.74, abs=0.03)
    assert shares == sorted(shares)  # вид не пропадает с высотой


def test_sea_shares_without_wall_sees_sea_from_ground_floor():
    assert analysis.sea_shares(surface(wall=None), NORTH, FLOORS)[0] == pytest.approx(0.74, abs=0.03)


def test_sea_shares_facing_away_from_sea_is_zero():
    south = Facade("u", 500.0, 300.0, 180.0, "S")

    assert max(analysis.sea_shares(surface(wall=None), south, FLOORS)) == 0.0


def test_sea_shares_facade_near_raster_edge_does_not_crash_and_counts_missing_as_not_visible():
    edge = Facade("u", 500.0, 5.0, 180.0, "S")  # лучи сразу уходят за нижний край

    assert max(analysis.sea_shares(surface(), edge, FLOORS)) == 0.0


def test_sea_shares_nodata_pixels_do_not_block():
    s = surface()
    s.heights[49:51, :] = np.nan  # дыра вместо стены

    assert analysis.sea_shares(s, NORTH, FLOORS)[0] == pytest.approx(0.74, abs=0.03)


def test_sector_shares_clipped_to_facade_window():
    s = surface(wall=None)

    inside = analysis.sector_shares(s, NORTH, (0,), 340, 20)
    outside = analysis.sector_shares(s, NORTH, (0,), 120, 240)
    wrap = analysis.sector_shares(s, NORTH, (0,), 350, 10)  # переход через север

    assert inside == [1.0] and outside == [0.0] and wrap == [1.0]


def test_sun_rows_in_and_out_of_sector_and_wall_height_threshold():
    s = surface()
    az = {6: 10.0, 12: 150.0}  # первый азимут в секторе фасада на север, второй — нет

    rows = analysis.sun_rows(s, NORTH, FLOORS, az)

    assert rows[0].from_floor is not None and 5 <= rows[0].from_floor <= 9  # стена 30 м в ~200 м: горизонт <2° с ~23 м
    assert rows[0].over_sea is True  # с верхнего этажа луч доходит до моря
    assert rows[1].from_floor is None and rows[1].over_sea is False


def test_openness_canyon_ratio_is_wall_height_over_distance():
    svf, ratio = analysis.openness(surface(), NORTH, floor=0)

    assert ratio == pytest.approx(30 / 200, abs=0.03) and 0.0 < svf < 1.0


def test_openness_open_field_has_full_sky_and_zero_ratio():
    svf, ratio = analysis.openness(surface(wall=None), NORTH, floor=0)

    assert svf == pytest.approx(1.0, abs=0.01) and ratio == 0.0


def test_openness_own_building_wall_is_not_the_street_opposite():
    h = np.zeros((N, N), dtype=np.float32)
    h[69, :] = 40.0  # своя стена на y≈300–310, в 10 м от точки фасада (500, 290); дальше стена 30 м на y≈500
    h[49:51, :] = 30.0
    s = Surface(heights=h, x0=0.0, y0=1000.0, res=10.0, sea=np.zeros((N, N), dtype=bool))
    facade = Facade("u", 500.0, 290.0, 0.0, "N")
    own = [[(0.0, 298.0), (1000.0, 298.0), (1000.0, 312.0), (0.0, 312.0), (0.0, 298.0)]]

    _, with_own = analysis.openness(s, facade, 0, own)
    _, without = analysis.openness(s, facade, 0)

    assert with_own == pytest.approx(30 / 210, abs=0.03) and without > 3.0


def test_openness_height_is_the_front_strip_not_the_tower_behind():
    h = np.zeros((N, N), dtype=np.float32)
    h[49:51, :] = 12.0  # лицевая полоса 20 м
    h[45:48, :] = 80.0  # башня глубже
    s = Surface(heights=h, x0=0.0, y0=1000.0, res=10.0, sea=np.zeros((N, N), dtype=bool))

    assert analysis.openness(s, NORTH, 0)[1] == pytest.approx(12 / 200, abs=0.03)


LM = Landmark("tower", "Q0", 41.0, 2.0, top_m=100.0, base_m=20.0)


def test_landmark_shares_out_of_sector_or_too_far_is_zero():
    s = surface(wall=None)
    # башня на 1 км севернее по широте (≈0.009°), но фасад смотрит на юг
    far_north = Landmark("t", "Q0", 41.009, 2.0, 100.0, 20.0)
    south = Facade("u", 500.0, 300.0, 180.0, "S")

    assert analysis.landmark_shares(s, south, (0,), far_north, 41.0, 2.0, 500.0, 300.0) == [0.0]
    assert analysis.landmark_shares(
        s, NORTH, (0,), Landmark("t", "Q0", 45.0, 2.0, 100.0, 20.0), 41.0, 2.0, 500.0, 300.0
    ) == [0.0]  # >5 км


def test_landmark_shares_visible_over_flat_ground_and_hidden_behind_wall():
    near = Landmark("t", "Q0", 41.005, 2.0, 60.0, 0.0)  # ≈556 м севернее, дальше стены (≈200 м)

    flat = analysis.landmark_shares(surface(wall=None), NORTH, (0, 19), near, 41.0, 2.0, 500.0, 300.0)
    walled = analysis.landmark_shares(surface(), NORTH, (0, 19), near, 41.0, 2.0, 500.0, 300.0)

    assert flat == [1.0, 1.0] and walled[0] < flat[0] and walled[1] >= walled[0]


@settings(max_examples=40, deadline=None)
@given(
    heights=st.lists(st.floats(0, 80), min_size=400, max_size=400),
    az=st.floats(0, 359),
)
def test_sea_and_sector_shares_never_decrease_with_floor(heights, az):
    h = np.array(heights, dtype=np.float32).reshape(20, 20)
    sea = np.zeros((20, 20), dtype=bool)
    sea[:6, :] = True
    s = Surface(heights=h, x0=0.0, y0=200.0, res=10.0, sea=sea)
    f = Facade("u", 100.0, 100.0, az, None)

    a = analysis.sea_shares(s, f, tuple(range(12)))
    b = analysis.sector_shares(s, f, tuple(range(12)), az - 30, az + 30)

    assert a == sorted(a) and b == sorted(b)
