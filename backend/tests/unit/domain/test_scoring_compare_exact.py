"""Скоринг и сравнение: точные числа и поля — ловят подмену весов, ключей и порядка разрешения ничьих."""

import pytest

from odin_api.domain.compare import CellIn, compare_rows
from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.scoring import best_match, compare, rank, score_candidate


def uv(code="a", value=True, *, status="known", conf=0.8, level="hotel", label="отель", uid="u1", details=None):
    return UnitValue(uid, level, label, code, value, details or {}, conf, status, (f"o-{uid}",))


def cond(code="a", op="eq", value=True, **kw) -> Condition:
    return Condition(feature_code=code, op=op, value=value, **kw)


def query(must=(), nice=()) -> ParsedQuery:
    return ParsedQuery(must=list(must), nice=list(nice))


def score(values, q) -> float:
    r = score_candidate(Candidate("h", "H", tuple(values)), q)
    assert r is not None
    return r.score


def test_score_single_must_match_equals_confidence() -> None:
    assert score([uv(conf=0.8)], query([cond()])) == 0.8


def test_score_nice_has_half_weight_relative_to_must() -> None:
    values = [uv("a", conf=0.8), uv("b", conf=0.6, uid="u2")]

    assert score(values, query([cond("a")], [cond("b")])) == round((0.8 + 0.5 * 0.6) / 1.5, 4)


def test_score_unknown_nice_lowers_score_by_its_weight() -> None:
    assert score([uv("a", conf=0.8)], query([cond("a")], [cond("b")])) == round(0.8 / 1.5, 4)


def test_score_conflict_counts_zero_credit_with_half_weight() -> None:
    values = [uv("a", conf=0.8), uv("b", status="conflict", uid="u2")]

    assert score(values, query([cond("a"), cond("b")])) == round(0.8 / 1.5, 4)
    assert score([uv("b", status="conflict")], query([cond("b")])) == 0.0


def test_score_is_rounded_to_four_digits() -> None:
    assert score([uv(conf=0.123456)], query([cond()])) == 0.1235


def test_score_no_conditions_is_zero_not_division_error() -> None:
    assert score([uv()], query()) == 0.0


def test_score_candidate_mismatch_on_must_returns_none_but_nice_mismatch_keeps_hotel() -> None:
    assert score_candidate(Candidate("h", "H", (uv(value=False),)), query([cond()])).matched_count == 0
    assert score([uv(value=False)], query(nice=[cond()])) == 0.0


def test_score_candidate_keeps_matches_in_query_order() -> None:
    r = score_candidate(Candidate("h", "H", (uv("a"), uv("b", uid="u2"))), query([cond("a")], [cond("b")]))

    assert r is not None and [(m.feature_code, m.required) for m in r.matches] == [("a", True), ("b", False)]


def test_best_match_copies_unit_fields_into_match() -> None:
    v = uv("a", 42.0, level="facade", label="запад", details={"from_floor": 3}, conf=0.9)

    m = best_match(cond("a", "lte", 50), True, [v])

    assert (m.feature_code, m.status, m.value, m.details, m.observation_ids) == (
        "a", "match", 42.0, {"from_floor": 3}, ("o-u1",)
    )  # fmt: skip
    assert (m.unit_id, m.unit_label, m.confidence, m.required) == ("u1", "запад, с 3-го этажа", 0.9, True)


def test_best_match_stale_confidence_is_scaled_and_fresh_is_not() -> None:
    assert best_match(cond(), True, [uv(status="stale", conf=0.9)]).confidence == 0.63
    assert best_match(cond(), True, [uv(status="known", conf=0.9)]).confidence == 0.9


def test_best_match_confidence_clamped_to_unit_interval_and_rounded() -> None:
    assert best_match(cond(), True, [uv(conf=1.5)]).confidence == 1.0
    assert best_match(cond(), True, [uv(conf=-0.2)]).confidence == 0.0
    assert best_match(cond(), True, [uv(conf=0.123456)]).confidence == 0.1235


def test_best_match_without_units_of_feature_is_unknown_with_its_code() -> None:
    m = best_match(cond("zzz"), False, [uv("a")])

    assert (m.feature_code, m.status, m.required, m.unit_id) == ("zzz", "unknown", False, None)


def test_best_match_prefers_higher_confidence_then_label_then_unit_id() -> None:
    low, high = uv(conf=0.5, uid="u1", label="б"), uv(conf=0.9, uid="u2", label="в")
    assert best_match(cond(), True, [low, high]).unit_id == "u2"
    a, b = uv(uid="u9", label="а", level="facade"), uv(uid="u1", label="б", level="facade")
    assert best_match(cond(), True, [b, a]).unit_id == "u9"
    same1, same2 = uv(uid="u2", label="а", level="facade"), uv(uid="u1", label="а", level="facade")
    assert best_match(cond(), True, [same1, same2]).unit_id == "u1"


def test_best_match_unit_without_label_sorts_before_labelled_ones() -> None:
    hotel, facade = uv(uid="u2", level="hotel"), uv(uid="u1", level="facade", label="а")

    assert best_match(cond(), True, [facade, hotel]).unit_id == "u2"


@pytest.mark.parametrize(
    ("c", "actual", "expected"),
    [
        (cond(op="in", value="Excellent"), "excellent", True),
        (cond(op="in", value="Excellent"), "poor", False),
        (cond(op="in", value=None, values=["a", "B"]), "b", True),
        (cond(op="in", value=None), "a", False),
        (cond(op="in", value="a"), ["a"], None),
        (cond(op="in", value="3"), 3, True),
    ],
)
def test_compare_in_operator(c, actual, expected) -> None:
    assert compare(c, actual) is expected


def test_rank_ties_are_ordered_by_name_then_id() -> None:
    cands = [Candidate("h2", "Бета", (uv(),)), Candidate("h1", "бета", (uv(),)), Candidate("h3", "Альфа", (uv(),))]

    assert [r.hotel_id for r in rank(cands, query([cond()]), 10)] == ["h3", "h1", "h2"]


def cell(hotel="h1", code="a", value=True, **kw) -> CellIn:
    return CellIn(hotel, code, "Тихо", "dB", value, **kw)


def test_compare_rows_cell_dict_has_all_fields_and_row_has_unit() -> None:
    c = cell(value=40, details={"db": 40}, status="known", confidence=0.7, unit_label="запад")

    [row] = compare_rows(["h1"], [c])

    assert row["value_unit"] == "dB" and row["title"] == "Тихо" and row["feature_code"] == "a"
    assert row["cells"] == [
        {
            "hotel_id": "h1",
            "value": 40,
            "details": {"db": 40},
            "status": "known",
            "confidence": 0.7,
            "unit_label": "запад",
        }
    ]


def test_compare_rows_missing_cell_is_full_unknown_placeholder() -> None:
    [row] = compare_rows(["h1", "h2"], [cell("h1", status="known")])

    assert row["cells"][1] == {
        "hotel_id": "h2",
        "value": None,
        "details": {},
        "status": "unknown",
        "confidence": 0.0,
        "unit_label": None,
    }


def test_compare_rows_unrecognised_status_ranks_as_unknown_not_above_it() -> None:
    bogus, unknown = cell(status="bogus", confidence=0.1), cell(status="unknown", confidence=0.9)

    [row] = compare_rows(["h1"], [bogus, unknown])

    assert row["cells"][0]["confidence"] == 0.9


def test_compare_rows_same_status_and_confidence_best_unit_is_label_maximum() -> None:
    a, b = cell(unit_label="А"), cell(unit_label=None)

    [row] = compare_rows(["h1"], [b, a])

    assert row["cells"][0]["unit_label"] == "А"


def test_compare_rows_bool_over_units_carries_summary_like_hotel_screen() -> None:
    sides = [
        cell(value=v, status="known", unit_label=s)
        for v, s in [(True, "СВ"), (False, "СЗ"), (True, "ЮВ"), (None, "ЮЗ")]
    ]

    [row] = compare_rows(["h1"], sides)

    assert (row["cells"][0]["units_total"], row["cells"][0]["units_positive"]) == (4, 2)


def test_compare_rows_single_unit_or_numbers_have_no_summary() -> None:
    [one] = compare_rows(["h1"], [cell(value=True, status="known")])
    [nums] = compare_rows(["h1"], [cell(value=40, status="known"), cell(value=50, status="known")])

    assert "units_total" not in one["cells"][0] and "units_total" not in nums["cells"][0]
