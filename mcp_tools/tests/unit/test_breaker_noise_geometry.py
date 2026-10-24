import pytest

from odin_mcp.domain.breaker import CircuitBreaker
from odin_mcp.domain.geometry import angle_diff, arc_azimuths, bearing_deg, in_sector, local_area_km2, side_label
from odin_mcp.domain.noise import is_quiet, proxy_db


class FakeMono:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_breaker_opens_after_threshold_then_half_open_then_closes():
    clock = FakeMono()
    b = CircuitBreaker(threshold=3, reset_after_s=30, monotonic=clock)
    for _ in range(3):
        b.record_failure()
    assert b.state == "open" and not b.allow()
    clock.t = 30.0
    assert b.state == "half_open" and b.allow()
    b.record_success()
    assert b.state == "closed"


def test_breaker_failure_in_half_open_reopens_immediately():
    clock = FakeMono()
    b = CircuitBreaker(threshold=3, reset_after_s=30, monotonic=clock)
    for _ in range(3):
        b.record_failure()
    clock.t = 31.0
    b.record_failure()
    assert b.state == "open"


def test_breaker_success_resets_failure_count():
    b = CircuitBreaker(threshold=2, reset_after_s=30, monotonic=FakeMono())
    b.record_failure()
    b.record_success()
    b.record_failure()
    assert b.state == "closed"


@pytest.mark.parametrize(("db", "period", "quiet"), [(49.9, "ln", True), (50.0, "ln", False), (54.9, "lden", True)])
def test_is_quiet_thresholds(db, period, quiet):
    assert is_quiet(db, period) is quiet


def test_proxy_db_primary_road_close_is_loud_and_shielded_side_quieter():
    front = proxy_db("primary", 15.0, False, None, 0)
    behind = proxy_db("primary", 15.0, True, None, 0)
    assert front >= 60 and behind < front - 5


def test_proxy_db_nothing_around_is_background_and_quiet():
    assert is_quiet(proxy_db(None, None, False, None, 0), "ln")


def test_proxy_db_bars_add_capped_noise():
    assert proxy_db(None, None, False, None, 100) - proxy_db(None, None, False, None, 0) == pytest.approx(8.0)


@pytest.mark.parametrize(("dx", "dy", "az"), [(0, 1, 0), (1, 0, 90), (0, -1, 180), (-1, 0, 270)])
def test_bearing_deg_cardinal(dx, dy, az):
    assert bearing_deg(dx, dy) == pytest.approx(az)


def test_angle_sector_and_side_wraparound():
    assert angle_diff(350, 10) == pytest.approx(-20)
    assert in_sector(355, 10, 20) and not in_sector(320, 10, 20)
    assert side_label(359) == "N" and side_label(225) == "SW"
    assert arc_azimuths(350, 10, 10) == [350, 0, 10]


def test_local_area_km2_square_one_km():
    dlat = 1 / 111.32
    assert local_area_km2(
        [(2.0, 41.0), (2.0 + dlat / 0.7547, 41.0), (2.0 + dlat / 0.7547, 41.0 + dlat), (2.0, 41.0 + dlat)]
    ) == pytest.approx(1.0, rel=0.01)
