"""Скоринг поиска: must/nice, unknown, конфликт, юниты фасадов, стабильный порядок."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.scoring import best_match, evaluate, rank


def uv(
    code: str = "quiet_side",
    value: object = True,
    *,
    status: str = "known",
    conf: float = 0.9,
    level: str = "hotel",
    label: str = "отель",
    unit_id: str = "u1",
    details: dict | None = None,
) -> UnitValue:
    return UnitValue(
        unit_id=unit_id,
        level=level,
        label=label,
        feature_code=code,
        value=value,  # type: ignore[arg-type]
        details=details or {},
        confidence=conf,
        status=status,
        observation_ids=(f"o-{unit_id}",),
    )


def cond(code: str = "quiet_side", op: str = "eq", value: object = True, detail: str | None = None) -> Condition:
    return Condition(feature_code=code, op=op, value=value, detail=detail)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("op", "wanted", "actual", "expected"),
    [
        ("eq", True, True, "match"),
        ("eq", True, False, "mismatch"),
        ("eq", False, False, "match"),
        ("eq", True, 1, "unknown"),  # bool против числа несравнимы
        ("neq", True, False, "match"),
        ("lte", 15, 15, "match"),  # граница включительно
        ("lte", 15, 15.01, "mismatch"),
        ("gte", 10, 10, "match"),
        ("gte", 10, 9.5, "mismatch"),
        ("lte", 15, "близко", "unknown"),
        ("lte", 15, True, "unknown"),
        ("eq", "Excellent", "excellent", "match"),
        ("eq", 3, 3.0, "match"),
        ("eq", "3", 3, "unknown"),
        ("lte", 15, None, "unknown"),
    ],
)
def test_evaluate_scalar_by_op_returns_expected_status(op, wanted, actual, expected):
    assert evaluate(cond(op=op, value=wanted), uv(value=actual)) == expected


def test_evaluate_in_matches_casefolded_values():
    c = Condition(feature_code="x", op="in", values=["Excellent", "Good"])
    assert evaluate(c, uv("x", "good")) == "match"
    assert evaluate(c, uv("x", "poor")) == "mismatch"


def test_evaluate_detail_compares_details_not_scalar():
    c = cond("pets_allowed", "gte", 10, detail="max_weight_kg")
    assert evaluate(c, uv("pets_allowed", True, details={"max_weight_kg": 8})) == "mismatch"
    assert evaluate(c, uv("pets_allowed", True, details={"max_weight_kg": 12})) == "match"
    assert evaluate(c, uv("pets_allowed", True)) == "unknown"


@pytest.mark.parametrize(("status", "expected"), [("unknown", "unknown"), ("conflict", "conflict"), ("stale", "match")])
def test_evaluate_by_value_status_maps_to_match_status(status, expected):
    assert evaluate(cond(), uv(status=status)) == expected


def test_best_match_facade_feature_picks_matching_unit_and_names_floor():
    west = uv("sunset_view", level="facade", label="западный фасад", unit_id="w", details={"from_floor": 5})
    east = uv("sunset_view", False, level="facade", label="восточный фасад", unit_id="e")
    m = best_match(cond("sunset_view"), True, [east, west])
    assert (m.status, m.unit_id, m.unit_label) == ("match", "w", "западный фасад, с 5-го этажа")


def test_best_match_no_values_is_unknown_without_unit():
    m = best_match(cond(), True, [])
    assert (m.status, m.unit_id, m.confidence, m.observation_ids) == ("unknown", None, 0.0, ())


def test_best_match_stale_value_lowers_confidence():
    assert best_match(cond(), True, [uv(status="stale", conf=1.0)]).confidence < 1.0


def candidate(hid: str, name: str, *values: UnitValue) -> Candidate:
    return Candidate(hotel_id=hid, name=name, values=values)


def test_rank_must_mismatch_excludes_hotel():
    q = ParsedQuery(must=[cond()])
    out = rank([candidate("a", "A", uv(value=False)), candidate("b", "B", uv())], q, 10)
    assert [r.hotel_id for r in out] == ["b"]


def test_rank_must_unknown_is_penalised_not_excluded():
    q = ParsedQuery(must=[cond()])
    out = rank([candidate("a", "A"), candidate("b", "B", uv())], q, 10)
    assert [r.hotel_id for r in out] == ["b", "a"]
    assert out[1].score < out[0].score


def test_rank_conflict_penalised_less_than_unknown():
    q = ParsedQuery(must=[cond("sea_view"), cond()])
    sea = uv("sea_view", unit_id="s")
    out = rank([candidate("a", "A", sea), candidate("b", "B", sea, uv(status="conflict"))], q, 10)
    assert [r.hotel_id for r in out] == ["b", "a"]


def test_rank_nice_is_soft_bonus():
    q = ParsedQuery(must=[cond()], nice=[cond("pool")])
    out = rank(
        [
            candidate("a", "A", uv()),
            candidate("b", "B", uv(), uv("pool", False, unit_id="p")),
            candidate("c", "C", uv(), uv("pool", unit_id="p")),
        ],
        q,
        10,
    )
    assert [r.hotel_id for r in out] == ["c", "a", "b"]  # a и b равны (нет бонуса) -> по имени


def test_rank_equal_scores_ordered_by_name_then_id():
    q = ParsedQuery(must=[cond()])
    hotels = [candidate("2", "Beta", uv()), candidate("9", "Alpha", uv()), candidate("1", "Alpha", uv())]
    assert [r.hotel_id for r in rank(hotels, q, 10)] == ["1", "9", "2"]


def test_rank_no_conditions_returns_hotels_by_name_with_zero_score():
    out = rank([candidate("b", "B"), candidate("a", "A")], ParsedQuery(), 10)
    assert [(r.hotel_id, r.score) for r in out] == [("a", 0.0), ("b", 0.0)]


def test_rank_zero_candidates_returns_empty():
    assert rank([], ParsedQuery(must=[cond()]), 10) == []


def test_rank_limit_cuts_results():
    out = rank([candidate(str(i), f"H{i}", uv()) for i in range(5)], ParsedQuery(must=[cond()]), 2)
    assert len(out) == 2


@given(st.permutations(["a", "b", "c", "d"]), st.lists(st.floats(0, 1), min_size=4, max_size=4))
def test_rank_order_independent_of_input_order(ids, confs):
    q = ParsedQuery(must=[cond()])
    base = [candidate(i, i.upper(), uv(conf=c)) for i, c in zip("abcd", confs, strict=True)]
    shuffled = sorted(base, key=lambda c: ids.index(c.hotel_id))
    assert [r.hotel_id for r in rank(shuffled, q, 10)] == [r.hotel_id for r in rank(base, q, 10)]


@given(st.floats(0, 1), st.floats(0, 1))
def test_rank_score_within_unit_interval(c1, c2):
    q = ParsedQuery(must=[cond()], nice=[cond("pool")])
    out = rank([candidate("a", "A", uv(conf=c1), uv("pool", conf=c2, unit_id="p"))], q, 1)
    assert 0.0 <= out[0].score <= 1.0


def test_rank_equal_score_prefers_bigger_margin_on_numeric_threshold():
    q = ParsedQuery(must=[cond("walk_to_beach", "lte", 15)])
    far, near = uv("walk_to_beach", 14.0), uv("walk_to_beach", 3.0)
    out = rank([candidate("a", "A", far), candidate("b", "B", near)], q, 10)
    assert [r.hotel_id for r in out] == ["b", "a"]


def test_rank_margin_for_gte_prefers_higher_value():
    q = ParsedQuery(must=[cond("green_shade", "gte", 1000)])
    out = rank([candidate("a", "A", uv("green_shade", 1100)), candidate("b", "B", uv("green_shade", 3000))], q, 10)
    assert [r.hotel_id for r in out] == ["b", "a"]
