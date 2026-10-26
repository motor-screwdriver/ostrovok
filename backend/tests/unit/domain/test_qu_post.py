"""Пост-обработка ответа LLM: LLM может ошибиться, мы — нет."""

import pytest

from odin_api.domain.qu_post import postprocess


def cond(code="quiet_side", op="eq", value=True, **extra):
    return {"feature_code": code, "op": op, "value": value, "detail": None, "source_text": code, **extra}


def run(raw, catalog, mode="llm"):
    return postprocess(raw, {e.code: e for e in catalog}, {"d:01", "d:06"}, mode)


def test_postprocess_valid_answer_is_kept(catalog):
    parsed = run({"must": [cond()], "nice": [cond("sea_view")], "location": "d:06", "unmapped": ["парк"]}, catalog)

    assert [c.feature_code for c in parsed.must] == ["quiet_side"]
    assert [c.feature_code for c in parsed.nice] == ["sea_view"]
    assert parsed.location == "d:06"
    assert parsed.unmapped == ["парк"]
    assert parsed.parsed_by == "llm"


def test_postprocess_unknown_feature_code_is_dropped_and_goes_to_unmapped(catalog):
    parsed = run({"must": [cond("hot_tub", source_text="джакузи в номере")], "nice": [], "unmapped": []}, catalog)

    assert parsed.must == []
    assert parsed.unmapped == ["джакузи в номере"]


@pytest.mark.parametrize(
    "bad",
    [
        cond("walk_to_beach", "lte", "близко"),  # lte без числа
        cond("pets_allowed", "gte", 10, detail="color"),  # поля details нет в каталоге
        cond("quiet_side", "eq", "очень"),  # boolean-признак со строкой
        cond("quiet_side", "bogus"),  # неизвестный оператор
    ],
)
def test_postprocess_invalid_condition_is_dropped(catalog, bad):
    parsed = run({"must": [bad], "nice": [], "unmapped": []}, catalog)

    assert parsed.must == []


def test_postprocess_missing_value_gets_catalog_default(catalog):
    parsed = run({"must": [cond(value=None)], "nice": [], "unmapped": []}, catalog)

    assert parsed.must[0].value is True


def test_postprocess_conflicting_features_both_stay_and_scoring_decides(catalog):
    raw = {"must": [cond("quiet_side")], "nice": [cond("sea_view", value=False)], "unmapped": []}

    parsed = run(raw, catalog)

    assert (len(parsed.must), len(parsed.nice), parsed.unmapped) == (1, 1, [])


def test_postprocess_same_condition_with_opposite_value_keeps_first(catalog):
    raw = {"must": [cond("quiet_side"), cond("quiet_side", value=False)], "nice": [], "unmapped": []}

    assert [c.value for c in run(raw, catalog).must] == [True, False]


def test_postprocess_duplicates_collapse_must_wins_over_nice(catalog):
    parsed = run({"must": [cond(), cond()], "nice": [cond()], "unmapped": []}, catalog)

    assert (len(parsed.must), len(parsed.nice)) == (1, 0)


def test_postprocess_unknown_location_becomes_none(catalog):
    assert run({"must": [], "nice": [], "location": "d:99", "unmapped": []}, catalog).location is None


@pytest.mark.parametrize("raw", [{}, {"must": "oops", "nice": None, "unmapped": 5}, {"must": [None, 3, "x"]}])
def test_postprocess_garbage_does_not_crash(catalog, raw):
    parsed = run(raw, catalog)

    assert parsed.must == [] and parsed.nice == []


def test_postprocess_empty_query_result_is_empty(catalog):
    parsed = run({"must": [], "nice": [], "location": None, "unmapped": []}, catalog)

    assert (parsed.must, parsed.nice, parsed.unmapped, parsed.location) == ([], [], [], None)


def test_postprocess_whole_query_unmapped_is_preserved(catalog):
    parsed = run({"must": [], "nice": [], "unmapped": ["  рядом   зарядка ", "рядом зарядка", ""]}, catalog)

    assert parsed.unmapped == ["рядом зарядка"]


@pytest.mark.parametrize(
    ("c", "kept"),
    [
        (cond("walk_to_beach", "gte", 5), True),  # gte с числом
        (cond("walk_to_beach", "gte", "много"), False),
        (cond("walk_to_beach", "gte", True), False),  # bool — не число
        (cond("walk_to_beach", "lte", 5.5), True),
        (cond("air_quality", "in", None, values=["good"]), True),
        (cond("air_quality", "in", "good"), True),
        (cond("air_quality", "in", None), False),  # in без вариантов
        (cond("walk_to_beach", "eq", 12), True),  # число для не-boolean признака
        (cond("pets_allowed", "gte", 10, detail="max_weight_kg"), True),
        (cond("pets_allowed", "eq", 10, detail="max_weight_kg"), True),
    ],
)
def test_postprocess_operator_value_validation_table(catalog, c, kept):
    parsed = run({"must": [c], "nice": []}, catalog)

    assert bool(parsed.must) is kept


def test_postprocess_neq_and_eq_without_value_get_catalog_default(catalog):
    parsed = run({"must": [cond("quiet_side", "neq", None), cond("walk_to_beach", "eq", None)], "nice": []}, catalog)

    assert [(c.feature_code, c.op, c.value) for c in parsed.must] == [
        ("quiet_side", "neq", True),
        ("walk_to_beach", "eq", 15),
    ]


def test_postprocess_invalid_item_without_text_is_silently_dropped_and_blank_unmapped_ignored(catalog):
    parsed = run(
        {"must": [{"feature_code": 5}, "мусор"], "nice": [], "unmapped": ["  ", 5, "парк   рядом", "парк рядом"]},
        catalog,
    )

    assert parsed.must == [] and parsed.unmapped == ["парк рядом"]


def test_postprocess_invalid_item_keeps_its_text_as_unmapped(catalog):
    parsed = run({"must": [{"feature_code": 5, "op": "eq", "source_text": "странное"}], "nice": []}, catalog)

    assert parsed.unmapped == ["странное"]


def test_postprocess_unmapped_text_is_truncated_to_limit(catalog):
    parsed = run({"must": [], "nice": [], "unmapped": ["а" * 500]}, catalog)

    assert parsed.unmapped == ["а" * 300]


def test_postprocess_dropped_condition_text_is_not_reported_when_same_text_is_used_by_kept_one(catalog):
    parsed = run({"must": [cond(source_text="тихо")], "nice": [], "unmapped": ["тихо"]}, catalog)

    assert parsed.unmapped == []
