from datetime import UTC, datetime, timedelta

import pytest

from odin_agents.domain.fold import Obs, fold
from odin_agents.domain.trust import Trust

NOW = datetime(2026, 10, 1, tzinfo=UTC)
TRUST = Trust(source_reliability={}, method_quality={})  # пороги по умолчанию: конфликт 0.5, known 0.4


def ob(
    id_: str,
    value: object,
    method: str = "geo_compute",
    conf: float = 0.8,
    age: float = 0,
    source: str = "src",
    details: dict[str, object] | None = None,
) -> Obs:
    return Obs(id_, value, source, method, conf, NOW - timedelta(days=age), details or {})  # type: ignore[arg-type]


def run(*obs: Obs, tol: float = 0, ttl: int = 365) -> object:
    return fold(list(obs), tolerance=tol, ttl_days=ttl, trust=TRUST, now=NOW)


def test_fold_no_observations_unknown_rechecked_in_a_week() -> None:
    r = run()
    assert (r.status, r.value, r.confidence, r.next_check_at) == ("unknown", None, 0.0, NOW + timedelta(days=7))


@pytest.mark.parametrize(("ttl", "days"), [(365, 7), (3, 3), (0, 7)])
def test_fold_unknown_recheck_interval_is_short_and_capped_by_ttl(ttl: int, days: int) -> None:
    assert run(ob("a", None), ttl=ttl).next_check_at == NOW + timedelta(days=days)


def test_fold_only_null_observations_unknown_but_keeps_ids() -> None:
    r = run(ob("a", None), ob("b", None))
    assert (r.status, r.value, r.observation_ids) == ("unknown", None, ["a", "b"])


def test_fold_single_observation_known_with_its_details_and_next_check() -> None:
    r = run(ob("a", True, details={"from_floor": 5}, age=10), ttl=365)
    assert (r.status, r.value, r.details, r.observation_ids) == (
        "known",
        True,
        {"from_floor": 5, "verification_status": "independently_verified"},
        ["a"],
    )
    assert r.confidence == pytest.approx(0.8 * 2 ** (-10 / 365))
    assert r.next_check_at == NOW - timedelta(days=10) + timedelta(days=365)


def test_fold_two_agreeing_raise_confidence() -> None:
    r = run(ob("a", True, conf=0.8), ob("b", True, method="osm_tag", conf=0.6))
    assert r.confidence == pytest.approx(1 - 0.2 * 0.4)
    assert r.observation_ids == ["a", "b"]


def test_fold_agreement_is_capped() -> None:
    r = run(ob("a", 1.0, conf=1.0), ob("b", 1.0, conf=1.0))
    assert r.confidence == pytest.approx(0.99)


@pytest.mark.parametrize(
    ("other", "tol", "conflict"),
    [
        (12.0, 3, False),  # внутри tolerance
        (13.0, 3, False),  # ровно на границе — ещё совпадение
        (13.5, 3, True),  # сверх — конфликт
        (10.0, 0, False),
        (10.5, 0, True),
    ],
)
def test_fold_numeric_tolerance_boundaries(other: float, tol: float, conflict: bool) -> None:
    r = run(ob("a", 10.0, method="official_dataset"), ob("b", other), tol=tol)
    assert r.has_conflict is conflict
    assert r.status == ("conflict" if conflict else "known")
    assert r.value == 10.0


def test_fold_conflict_keeps_both_values_with_sources() -> None:
    r = run(ob("a", False, method="official_dataset", source="bcn_noise_map"), ob("b", True, source="osm"))
    assert r.conflict is not None
    vals = {(v["value"], v["source"], v["observation_id"]) for v in r.conflict["values"]}
    assert vals == {(False, "bcn_noise_map", "a"), (True, "osm", "b")}
    assert r.value is False  # официальный датасет главнее гео-оценки


def test_fold_low_confidence_divergence_is_not_conflict() -> None:
    r = run(ob("a", True, conf=0.8), ob("b", False, method="text_extract", conf=0.42))
    assert (r.has_conflict, r.status, r.value) == (False, "known", True)


def test_fold_unverified_hotelier_cannot_override_computation() -> None:
    r = run(ob("geo", False, conf=0.85), ob("h", True, method="hotelier", conf=0.95, source="hotelier"))
    assert (r.value, r.has_conflict, r.status) == (False, False, "known")


def test_fold_hotelier_cannot_override_official_dataset() -> None:
    r = run(
        ob("off", False, method="official_dataset", conf=0.9, source="bcn_noise_map"),
        ob("h", True, method="hotelier", conf=0.95, source="hotelier"),
    )
    assert (r.value, r.status, r.confidence) == (False, "known", 0.9)
    assert "h" in r.observation_ids


def test_fold_hotelier_agreeing_with_dataset_has_no_disagreement() -> None:
    r = run(ob("off", True, method="official_dataset"), ob("h", True, method="hotelier", source="hotelier"))
    assert "disagrees_with" not in r.details


def test_fold_repeated_collections_of_one_source_do_not_confirm() -> None:
    """H1: 8 одинаковых сборов одного источника — одно наблюдение, а не 8 подтверждений."""
    same = [ob(f"o{i}", True, conf=0.8, age=8 - i) for i in range(8)]
    r = run(*same)
    assert r.confidence == pytest.approx(0.8 * 2 ** (-1 / 365))
    assert r.observation_ids == ["o7"]


def test_fold_independent_sources_do_confirm() -> None:
    r = run(ob("a", True, conf=0.8, source="s1"), ob("b", True, conf=0.8, source="s2"))
    assert r.confidence == pytest.approx(1 - 0.2 * 0.2)


def test_fold_source_does_not_conflict_with_its_own_old_observation() -> None:
    """H2: новое наблюдение источника заменяет его старое, а не спорит с ним."""
    r = run(ob("old", False, conf=0.9, age=30, source="rules"), ob("new", True, conf=0.9, source="rules"))
    assert (r.has_conflict, r.status, r.value, r.observation_ids) == (False, "known", True, ["new"])


def test_fold_latest_null_from_source_replaces_its_old_value() -> None:
    r = run(ob("old", True, age=5), ob("new", None))
    assert (r.status, r.value) == ("unknown", None)


def test_fold_newer_hotelier_answer_wins_without_conflict() -> None:
    r = run(
        ob("old", True, method="hotelier", conf=0.95, age=5),
        ob("new", False, method="hotelier", conf=0.95, age=1),
        ttl=0,
    )
    assert (r.value, r.has_conflict, r.observation_ids) == (None, False, ["new"])


def test_fold_all_observations_expired_is_stale_with_last_value() -> None:
    r = run(ob("a", True, age=40), ob("b", True, age=50), ttl=30)
    assert (r.status, r.value, r.has_conflict) == ("stale", True, False)


def test_fold_expired_observation_ignored_when_fresh_exists() -> None:
    r = run(ob("old", False, method="official_dataset", conf=0.95, age=31), ob("new", True, conf=0.8), ttl=30)
    assert (r.status, r.value, r.has_conflict, r.observation_ids) == ("known", True, False, ["new"])


def test_fold_exactly_at_ttl_is_not_stale() -> None:
    r = run(ob("a", True, conf=0.9, age=30), ttl=30)
    assert r.status == "known"
    assert r.confidence == pytest.approx(0.45)


def test_fold_low_total_confidence_is_unknown_with_best_guess() -> None:
    r = run(ob("a", True, method="text_extract", conf=0.3))
    assert (r.status, r.value) == ("unknown", True)


def test_fold_zero_ttl_never_stale_and_no_next_check() -> None:
    r = run(ob("a", 3, conf=0.9, age=10_000), ttl=0)
    assert (r.status, r.next_check_at) == ("known", None)


def test_fold_conflict_between_two_non_winners_detected() -> None:
    # 0 ~ 3 ~ 6 при tolerance 3, но 0 и 6 расходятся — порядок не важен, конфликт есть
    r = run(ob("a", 3.0, method="official_dataset"), ob("b", 0.0), ob("c", 6.0, method="osm_tag"), tol=3)
    assert r.has_conflict is True


def test_fold_bool_true_does_not_agree_with_number_one() -> None:
    r = run(ob("a", True, method="official_dataset"), ob("b", 1))
    assert r.has_conflict is True


def test_fold_next_check_uses_newest_supporting_observation() -> None:
    r = run(ob("a", True, age=100), ob("b", True, age=10), ttl=365)
    assert r.next_check_at == NOW - timedelta(days=10) + timedelta(days=365)


def test_fold_status_lifecycle_unknown_known_conflict_known_stale() -> None:
    a, b = ob("a", True, source="osm"), ob("b", False, source="other")
    hotelier = ob("h", True, method="hotelier", source="hotelier")

    statuses = [
        run().status,
        run(a).status,
        run(a, b).status,
        run(a, b, hotelier).status,  # неподтверждённый отельер не разрешает спор
        run(ob("a", True, age=400), ttl=365).status,  # всё протухло
    ]

    assert statuses == ["unknown", "known", "conflict", "conflict", "stale"]


def test_fold_observed_at_in_future_does_not_raise_and_stays_known() -> None:
    assert run(ob("a", True, age=-5)).status == "known"


def test_previous_spec_conflict_does_not_mark_the_current_feature_conflicted() -> None:
    claim = Obs(
        "old-claim",
        True,
        "hotelier",
        "hotelier",
        0.95,
        NOW,
        evidence={
            "quote": "Есть",
            "feature_spec_version": 1,
            "verification": {"status": "conflict"},
            "spec_compatible": False,
        },
    )
    result = fold([ob("external", False), claim], tolerance=0, ttl_days=365, trust=TRUST, now=NOW, spec_version=2)
    assert result.status == "known" and result.value is False and result.has_conflict is False
    assert "old-claim" in result.observation_ids
