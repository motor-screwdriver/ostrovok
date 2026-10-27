"""«Тихий номер с видом на закат» — обе вещи на одной стороне здания."""

from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.scoring import score_candidate


def facade(side: str, code: str, value: bool, conf: float = 0.9) -> UnitValue:
    return UnitValue(
        unit_id=f"{side}-{code}", level="facade", label=f"фасад {side}", feature_code=code, value=value,
        confidence=conf, status="known", facade_side=side, observation_ids=(f"o-{side}-{code}",),
    )  # fmt: skip


QUERY = ParsedQuery(
    must=[
        Condition(feature_code="quiet_side", op="eq", value=True),
        Condition(feature_code="sunset_view", op="eq", value=True),
    ]
)


def test_quiet_and_sunset_on_different_sides_is_not_a_full_match() -> None:
    split = Candidate("h1", "Split", (facade("SE", "quiet_side", True), facade("SE", "sunset_view", False),
                                     facade("NW", "quiet_side", False), facade("NW", "sunset_view", True)))  # fmt: skip

    ranked = score_candidate(split, QUERY)

    assert ranked is not None
    statuses = sorted(m.status for m in ranked.matches)
    assert statuses == ["match", "mismatch"]  # на одной стороне — только одно из двух
    assert len({m.unit_label for m in ranked.matches}) == 1


def test_side_with_both_conditions_is_chosen_and_named_once() -> None:
    both = Candidate("h2", "Both", (facade("SE", "quiet_side", True), facade("SE", "sunset_view", False),
                                    facade("W", "quiet_side", True, 0.8), facade("W", "sunset_view", True, 0.85)))  # fmt: skip

    ranked = score_candidate(both, QUERY)

    assert ranked is not None
    assert [m.status for m in ranked.matches] == ["match", "match"]
    assert {m.unit_id for m in ranked.matches} == {"W-quiet_side", "W-sunset_view"}


def test_single_facade_condition_keeps_best_unit_of_any_side() -> None:
    query = ParsedQuery(must=[Condition(feature_code="sunset_view", op="eq", value=True)])
    cand = Candidate("h3", "One", (facade("SE", "sunset_view", False), facade("NW", "sunset_view", True)))

    ranked = score_candidate(cand, query)

    assert ranked is not None and ranked.matches[0].unit_id == "NW-sunset_view"
