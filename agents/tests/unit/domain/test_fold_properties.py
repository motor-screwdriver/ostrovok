from datetime import UTC, datetime, timedelta

from hypothesis import given, settings
from hypothesis import strategies as st

from odin_agents.domain.fold import Obs, fold
from odin_agents.domain.trust import METHODS, Trust

NOW = datetime(2026, 10, 1, tzinfo=UTC)
TRUST = Trust(source_reliability={}, method_quality={})

values = st.one_of(st.booleans(), st.integers(-5, 5), st.sampled_from(["good", "fair"]), st.none())


@st.composite
def observations(draw: st.DrawFn) -> list[Obs]:
    n = draw(st.integers(0, 6))
    return [
        Obs(
            id=f"o{i}",
            value=draw(values),
            source=draw(st.sampled_from(["osm", "hotelier", "bcn"])),
            method=draw(st.sampled_from(METHODS)),
            confidence=draw(st.floats(0, 1)),
            observed_at=NOW - timedelta(days=draw(st.integers(-3, 400))),
        )
        for i in range(n)
    ]


@settings(max_examples=200)
@given(obs=observations(), perm=st.randoms(use_true_random=False), tol=st.sampled_from([0, 1, 2.5]))
def test_fold_result_independent_of_observation_order(obs: list[Obs], perm: object, tol: float) -> None:
    shuffled = list(obs)
    perm.shuffle(shuffled)  # type: ignore[attr-defined]
    a = fold(obs, tolerance=tol, ttl_days=180, trust=TRUST, now=NOW)
    b = fold(shuffled, tolerance=tol, ttl_days=180, trust=TRUST, now=NOW)
    assert a == b


@settings(max_examples=200)
@given(obs=observations(), ttl=st.integers(0, 400))
def test_fold_confidence_within_unit_interval(obs: list[Obs], ttl: int) -> None:
    r = fold(obs, tolerance=1, ttl_days=ttl, trust=TRUST, now=NOW)
    assert 0.0 <= r.confidence <= 1.0


@settings(max_examples=200)
@given(obs=observations(), conf=st.floats(0, 1), method=st.sampled_from(METHODS[1:]))
def test_fold_agreeing_observation_does_not_lower_confidence(obs: list[Obs], conf: float, method: str) -> None:
    before = fold(obs, tolerance=0, ttl_days=180, trust=TRUST, now=NOW)
    if before.value is None:
        return
    extra = Obs("zz", before.value, "extra", method, conf, NOW)
    after = fold([*obs, extra], tolerance=0, ttl_days=180, trust=TRUST, now=NOW)
    if after.value == before.value:
        assert after.confidence >= before.confidence - 1e-12
