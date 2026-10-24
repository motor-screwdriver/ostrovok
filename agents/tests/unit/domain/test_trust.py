from datetime import UTC, datetime, timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st

from odin_agents.domain.trust import Trust, confidence, freshness, is_expired

NOW = datetime(2026, 10, 1, tzinfo=UTC)
TRUST = Trust(
    source_reliability={"osm": 0.75, "bcn_noise_map": 0.95, "hotelier": 0.95},
    method_quality={"osm_tag": 0.8, "official_dataset": 0.95, "hotelier": 1.0, "geo_compute": 0.9},
    default_source_reliability=0.6,
)


def test_confidence_fresh_observation_is_reliability_times_quality() -> None:
    assert confidence(TRUST, "bcn_noise_map", "official_dataset", NOW, NOW, 30) == pytest.approx(0.95 * 0.95)


def test_confidence_unknown_source_uses_default_reliability() -> None:
    assert confidence(TRUST, "somewhere", "geo_compute", NOW, NOW, 30) == pytest.approx(0.6 * 0.9)


def test_confidence_unknown_method_is_zero() -> None:
    assert confidence(TRUST, "osm", "guess", NOW, NOW, 30) == 0.0


@pytest.mark.parametrize(
    ("age_days", "ttl_days", "expected"),
    [
        (0, 30, 1.0),
        (30, 30, 0.5),  # ровно на границе TTL — половина
        (60, 30, 0.25),
        (-5, 30, 1.0),  # observed_at в будущем — не «свежее свежего»
        (1000, 0, 1.0),  # ttl_days = 0 — не стареет
    ],
)
def test_freshness_table(age_days: float, ttl_days: int, expected: float) -> None:
    assert freshness(age_days, ttl_days) == pytest.approx(expected)


def test_confidence_at_ttl_boundary_halves() -> None:
    observed = NOW - timedelta(days=30)
    assert confidence(TRUST, "osm", "osm_tag", observed, NOW, 30) == pytest.approx(0.75 * 0.8 / 2)


def test_confidence_future_observed_at_not_above_base() -> None:
    observed = NOW + timedelta(days=3)
    assert confidence(TRUST, "osm", "osm_tag", observed, NOW, 30) == pytest.approx(0.75 * 0.8)


@pytest.mark.parametrize(
    ("age", "ttl", "expired"),
    [(30, 30, False), (30.0001, 30, True), (0, 30, False), (10_000, 0, False), (-1, 30, False)],
)
def test_is_expired_boundaries(age: float, ttl: int, expired: bool) -> None:
    assert is_expired(age, ttl) is expired


@given(
    rel=st.floats(0, 1.5),
    q=st.floats(0, 1.5),
    age=st.floats(-1000, 100_000),
    ttl=st.integers(0, 5000),
)
def test_confidence_always_within_unit_interval(rel: float, q: float, age: float, ttl: int) -> None:
    t = Trust(source_reliability={"s": rel}, method_quality={"m": q})
    c = confidence(t, "s", "m", NOW - timedelta(days=age), NOW, ttl)
    assert 0.0 <= c <= 1.0
