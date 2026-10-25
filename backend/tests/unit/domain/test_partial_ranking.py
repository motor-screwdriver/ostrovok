"""Measured conditions first, provenance tier second, no padding and explicit hard filters."""

from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.scoring import partition_rank

CODES = ["breakfast", "parking", "pool", "quiet_room"]


def hotel(i, count, *, attested=False):
    return Candidate(
        str(i),
        str(i),
        tuple(
            UnitValue(
                str(i),
                "hotel",
                "отель",
                code,
                index < count,
                status="unknown" if attested else "known",
                confidence=0 if attested else 0.8,
                details={"verification_status": "hotelier_attested", "attestation_confidence": 0.95}
                if attested
                else {},
                observation_ids=(f"source-{i}-{index}",),
            )
            for index, code in enumerate(CODES)
        ),
    )


def query():
    return ParsedQuery(must=[Condition(feature_code=code, op="eq", value=True) for code in CODES])


def test_four_three_two_one_and_zero_matches():
    main, pending = partition_rank([hotel(n, n) for n in range(5)], query())
    assert [(r.hotel_id, r.matched_count, r.total_conditions) for r in main] == [(str(n), n, 4) for n in (4, 3, 2, 1)]
    assert pending == []


def test_verified_beats_attested_without_changing_independent_confidence():
    main, _ = partition_rank([hotel(1, 3, attested=True), hotel(2, 3)], query())
    assert [r.hotel_id for r in main] == ["2", "1"]
    assert main[1].independently_verified_count == 0 and all(m.confidence == 0 for m in main[1].matches)


def test_zero_matches_unknown_stays_separate_and_unknown_is_not_false():
    unknown = Candidate("unknown", "U", ())
    main, pending = partition_rank([hotel(1, 1), hotel(0, 0), unknown], query())
    assert [r.hotel_id for r in main] == ["1"] and [r.hotel_id for r in pending] == ["unknown"]


def test_hard_filter_and_unknown_hard_requirement():
    q = query()
    q.must[-1].hard = True
    main, pending = partition_rank([hotel(4, 4), hotel(3, 3), Candidate("u", "U", ())], q)
    assert [r.hotel_id for r in main] == ["4"] and [r.hotel_id for r in pending] == ["u"]


def test_duplicate_conditions_and_detail_constraints_count_once():
    q = query()
    q.must.extend([q.must[0], q.must[0]])
    assert partition_rank([hotel(4, 4)], q)[0][0].total_conditions == 4
    q = ParsedQuery(
        must=[
            Condition(feature_code="pets_allowed", op="eq", value=True),
            Condition(feature_code="pets_allowed", op="gte", value=20, detail="max_weight_kg"),
        ]
    )
    dog = UnitValue("u", "hotel", "отель", "pets_allowed", True, details={"max_weight_kg": 10}, status="known")
    assert partition_rank([Candidate("h", "H", (dog,))], q)[0] == []


def test_cap_fifteen_and_unmapped_counts_without_becoming_a_match():
    q = query()
    q.unmapped = ["extra", "extra"]
    main, _ = partition_rank([hotel(i, 3) for i in range(20)], q, 99)
    assert len(main) == 15 and all(r.total_conditions == 5 and r.matched_count == 3 for r in main)


def test_must_importance_breaks_a_tie_between_equal_match_and_source_counts():
    q = ParsedQuery(
        must=[Condition(feature_code="breakfast", op="eq", value=True)],
        nice=[Condition(feature_code="parking", op="eq", value=True)],
    )
    must = Candidate("must", "Z", (UnitValue("u", "hotel", "", "breakfast", True, status="known", confidence=0.8),))
    nice = Candidate("nice", "A", (UnitValue("v", "hotel", "", "parking", True, status="known", confidence=0.8),))
    assert [r.hotel_id for r in partition_rank([nice, must], q)[0]] == ["must", "nice"]
