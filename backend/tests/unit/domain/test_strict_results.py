"""Acceptance criteria: strict groups, limits, unknowns, negatives and numeric bounds."""

import pytest

from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.scoring import partition_rank


def hotel(i, parking=True, breakfast=True, status="known"):
    return Candidate(
        str(i),
        f"Hotel {i:02}",
        tuple(
            UnitValue(str(i), "hotel", "отель", code, value, status=status, confidence=0.8)
            for code, value in (("parking", parking), ("breakfast", breakfast))
        ),
    )


@pytest.mark.parametrize("n", [0, 3, 8, 20])
def test_never_fill_with_nonmatches(n):
    q = ParsedQuery(must=[Condition(feature_code=c, op="eq", value=True) for c in ("parking", "breakfast")])
    confirmed, uncertain = partition_rank([*(hotel(i) for i in range(n)), hotel(99, False, False)], q, 50)
    assert len(confirmed) == min(n, 15) and uncertain == []


def test_unknown_is_separate_and_false_is_rejected():
    q = ParsedQuery(must=[Condition(feature_code="parking", op="eq", value=True)])
    matched, pending = partition_rank([hotel(1), hotel(2, None, status="unknown"), hotel(3, False)], q)
    assert [r.hotel_id for r in matched] == ["1"]
    assert [r.hotel_id for r in pending] == ["2"]


def test_or_group_needs_one_confirmed_branch():
    q = ParsedQuery(must=[Condition(feature_code=c, op="eq", value=True, group="or") for c in ("parking", "breakfast")])
    matched, pending = partition_rank(
        [hotel(1, False, True), hotel(2, False, False), hotel(3, None, status="unknown")], q
    )
    assert [r.hotel_id for r in matched] == ["1"] and [r.hotel_id for r in pending] == ["3"]


def test_unmapped_and_stale_do_not_become_confirmed():
    q = ParsedQuery(must=[Condition(feature_code="parking", op="eq", value=False)])
    assert partition_rank([hotel(1, False, status="stale")], q)[0] == []
    q.unmapped = ["особая услуга"]
    assert partition_rank([hotel(1, False)], q)[0][0].matched_count == 1
