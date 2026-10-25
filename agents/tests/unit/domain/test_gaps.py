"""Тесты, добавленные по выжившим мутантам mutmut: граничные значения и значения по умолчанию."""

from datetime import UTC, datetime, timedelta

import pytest

from odin_agents.domain.fold import Obs, fold
from odin_agents.domain.transforms import apply_transform, is_known_transform
from odin_agents.domain.trust import Trust, freshness, is_expired

NOW = datetime(2026, 10, 1, tzinfo=UTC)
TRUST = Trust(source_reliability={}, method_quality={})


def ob(id_, value, method="geo_compute", conf=0.8, age=0.0, details=None, source="src"):
    return Obs(id_, value, source, method, conf, NOW - timedelta(days=age), details or {})


def run(*obs, tol=0.0, ttl=365, trust=TRUST):
    return fold(list(obs), tolerance=tol, ttl_days=ttl, trust=trust, now=NOW)


# ---- Trust.from_dict ----
def test_trust_from_dict_reads_every_field_and_applies_documented_defaults() -> None:
    full = Trust.from_dict(
        {
            "source_reliability": {"a": 0.5},
            "method_quality": {"m": 0.7},
            "method_priority": ["m", "x"],
            "default_source_reliability": 0.3,
            "conflict_min_confidence": 0.6,
            "known_min_confidence": 0.2,
            "agreement_cap": 0.9,
        }
    )
    default = Trust.from_dict({"source_reliability": {}, "method_quality": {}})

    assert (full.source_reliability, full.method_quality, full.method_priority) == ({"a": 0.5}, {"m": 0.7}, ("m", "x"))
    assert (
        full.default_source_reliability,
        full.conflict_min_confidence,
        full.known_min_confidence,
        full.agreement_cap,
    ) == (0.3, 0.6, 0.2, 0.9)
    assert (
        default.default_source_reliability,
        default.conflict_min_confidence,
        default.known_min_confidence,
        default.agreement_cap,
    ) == (0.6, 0.5, 0.4, 0.99)
    assert default.method_priority[0] == "hotelier" and default.priority("unknown_method") == len(
        default.method_priority
    )
    assert full.reliability("zzz") == 0.3 and full.reliability("a") == 0.5


def test_freshness_halves_at_ttl_and_decays_for_ttl_of_one_day() -> None:
    assert freshness(10, 10) == pytest.approx(0.5)
    assert freshness(0.5, 1) == pytest.approx(2**-0.5)
    assert freshness(0.5, 10) < 1
    assert freshness(0, 10) == 1 and freshness(-3, 10) == 1


def test_is_expired_ttl_one_day_expires_after_one_day() -> None:
    assert is_expired(1.5, 1) and not is_expired(1.0, 1) and not is_expired(100, 0)


# ---- transforms ----
@pytest.mark.parametrize(
    ("name", "ok"),
    [
        ("osm_yesno", True),
        ("num", True),
        ("not", True),
        ("lte:500", True),
        ("gte:-1.5", True),
        ("eq:yes", True),
        ("lte:", False),
        ("rot13", False),
        ("", False),
    ],
)
def test_is_known_transform(name, ok) -> None:
    assert is_known_transform(name) is ok


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("4", 4.0), ("4S", 4.0), ("4 estrellas", 4.0), ("12,5", 12.5), ("-3", -3.0), ("abc", None), (5, 5.0)],
)
def test_apply_transform_num_extracts_first_number(raw, expected) -> None:
    assert apply_transform("num", raw) == expected


@pytest.mark.parametrize(
    ("name", "value", "expected"),
    [
        ("lte:500", 500, True),
        ("lte:500", 501, False),
        ("gte:5", 5, True),
        ("gte:5", 4.9, False),
        ("eq:Yes", " yes ", True),
        ("eq:yes", "no", False),
        ("not", True, False),
        ("not", "x", None),
        ("lte:5", "abc", None),
    ],
)
def test_apply_transform_comparisons_and_edges(name, value, expected) -> None:
    assert apply_transform(name, value) is expected


# ---- fold ----
def test_fold_unknown_has_empty_details_and_no_conflict_flag() -> None:
    r = run()

    assert r.details == {"verification_status": "unknown"} and r.has_conflict is False and r.conflict is None


def test_fold_conflict_view_lists_method_and_rounded_confidence_of_every_side() -> None:
    r = run(ob("a", True, "official_dataset", conf=0.9), ob("b", False, "osm_tag", conf=0.123456))
    r2 = run(ob("a", True, "official_dataset", conf=0.9), ob("b", False, "osm_tag", conf=0.55555555))

    assert r2.status == "conflict" and r.status == "known"  # 0.123 < порога: расхождение конфликтом не считается
    view = r2.conflict["values"]
    assert [(v["method"], v["observation_id"]) for v in view] == [("official_dataset", "a"), ("osm_tag", "b")]
    assert view[1]["confidence"] == 0.5556


def test_fold_confidence_exactly_at_conflict_threshold_counts_as_conflict() -> None:
    r = run(ob("a", True, conf=0.5, source="s1"), ob("b", False, conf=0.5, source="s2"))

    assert r.status == "conflict"


def test_fold_higher_confidence_wins_among_same_method() -> None:
    r = run(ob("a", True, conf=0.45), ob("b", False, conf=0.9))

    assert r.value is False


def test_fold_method_priority_beats_confidence() -> None:
    r = run(ob("a", True, "official_dataset", conf=0.6), ob("b", False, "geo_compute", conf=0.95))

    assert r.value is True


def test_fold_known_threshold_is_inclusive() -> None:
    assert run(ob("a", True, conf=0.4)).status == "known"
    assert run(ob("a", True, conf=0.39)).status == "unknown"


def test_fold_old_hotelier_answers_do_not_boost_confidence_of_newest() -> None:
    r = run(ob("a", True, "hotelier", conf=0.5, age=2), ob("b", True, "hotelier", conf=0.5, age=1), ttl=0)

    assert r.confidence == 0.0 and r.observation_ids == ["b"]


def test_fold_ttl_one_day_sets_next_check_one_day_after_last_confirmation() -> None:
    r = run(ob("a", True, age=0.2), ttl=1)

    assert r.next_check_at == NOW - timedelta(days=0.2) + timedelta(days=1)
    assert run(ob("a", True), ttl=0).next_check_at is None


def test_fold_no_conflict_means_conflict_view_is_none() -> None:
    assert run(ob("a", True), ob("b", True)).conflict is None
