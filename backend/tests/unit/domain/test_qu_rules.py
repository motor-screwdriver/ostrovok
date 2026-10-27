"""Query Understanding без LLM: синонимы каталога, отрицания, числа, районы, остаток → unmapped."""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from odin_api.domain.qu_rules import parse_rules


def conds(items):
    return [(c.feature_code, c.op, c.value, c.detail) for c in items]


RULE_CASES = [
    ("тихий номер", [("quiet_side", "eq", True, None)], [], None, []),
    ("ТИХИЙ  Номер!!!", [("quiet_side", "eq", True, None)], [], None, []),
    ("спакойный номер", [("quiet_side", "eq", True, None)], [], None, []),  # опечатка в слове > 5 букв
    ("без вида на закат", [("sunset_view", "eq", False, None)], [], None, []),
    ("не с собакой", [("pets_allowed", "eq", False, None)], [], None, []),
    ("не тихий", [("quiet_side", "eq", False, None)], [], None, []),
    (
        "тихий номер с видом на закат недалеко от моря",
        [("quiet_side", "eq", True, None), ("sunset_view", "eq", True, None), ("walk_to_beach", "lte", 15, None)],
        [],
        None,
        [],
    ),
    (
        "вид на закат желательно, тихо",
        [("quiet_side", "eq", True, None)],
        [("sunset_view", "eq", True, None)],
        None,
        [],
    ),
    ("до пляжа 10 минут пешком", [("walk_to_beach", "lte", 10, None)], [], None, []),
    ("в пределах 12 минут от пляжа", [("walk_to_beach", "lte", 12, None)], [], None, []),
    ("не дальше 500 м до пляжа", [("walk_to_beach", "lte", 500, "distance_m")], [], None, []),
    (
        "с собакой до 10 кг, рядом парк",
        [("pets_allowed", "eq", True, None), ("pets_allowed", "gte", 10, "max_weight_kg")],
        [],
        None,
        ["рядом парк"],
    ),
    ("тихий номер в Грасии", [("quiet_side", "eq", True, None)], [], "d:06", []),
    ("тихо в Ciutat Vella", [("quiet_side", "eq", True, None)], [], "d:01", []),
    ("у барселонеты тихо", [("quiet_side", "eq", True, None)], [], "b:01", []),
    ("рядом зарядка для электромобиля", [], [], None, ["рядом зарядка для электромобиля"]),
    ("тихий и чтобы был ледяной каток", [("quiet_side", "eq", True, None)], [], None, ["был ледяной каток"]),
    ("тихий номер, шум не нужен, поедем", [("quiet_side", "eq", True, None)], [], None, ["шум не нужен"]),
    ("тихий номер, не нужны, поездка", [("quiet_side", "eq", True, None)], [], None, []),  # без признака — не заявка
    ("", [], [], None, []),
    ("   ", [], [], None, []),
    ("асдф", [], [], None, ["асдф"]),
]

RULE_CASES = [(t, m, n, loc, [" ".join(u.split()) for u in unknown]) for t, m, n, loc, unknown in RULE_CASES]


@pytest.mark.parametrize(("text", "must", "nice", "location", "unmapped"), RULE_CASES)
def test_parse_rules_by_text_returns_expected_conditions(catalog, districts, text, must, nice, location, unmapped):
    parsed = parse_rules(text, catalog, districts)

    assert conds(parsed.must) == must
    assert conds(parsed.nice) == nice
    assert parsed.location == location
    assert parsed.unmapped == unmapped
    assert parsed.parsed_by == "rules"


def test_parse_rules_contradiction_keeps_both_conditions(catalog, districts):
    parsed = parse_rules("тихо и вид на закат, не с собакой", catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["quiet_side", "sunset_view", "pets_allowed"]


def test_parse_rules_typo_in_short_word_is_not_guessed(catalog, districts):
    parsed = parse_rules("вид на мроре", catalog, districts)  # слово из 5 букв: правило «> 5 букв» не включается

    assert parsed.must == []
    assert parsed.unmapped


@pytest.mark.parametrize("variant", ["Тихий номер", "тихий   номер", "ТИХИЙ НОМЕР.", "тихий номер,"])
def test_parse_rules_cosmetic_variants_give_same_result(catalog, districts, variant):
    assert parse_rules(variant, catalog, districts).must == parse_rules("тихий номер", catalog, districts).must


@settings(max_examples=150, deadline=None)
@given(st.text(max_size=120))
def test_parse_rules_any_text_never_crashes_and_uses_catalog_codes(catalog, districts, text):
    codes = {e.code for e in catalog}

    parsed = parse_rules(text, catalog, districts)

    assert {c.feature_code for c in [*parsed.must, *parsed.nice]} <= codes
    assert all(u.strip() for u in parsed.unmapped)


def test_english_leftover_stays_latin_without_service_words(catalog, districts):
    parsed = parse_rules("tikhiy hotel with rooftop jacuzzi", catalog, districts)  # транслит: «тихий»

    assert [c.feature_code for c in parsed.must] == ["quiet_side"] and parsed.unmapped == ["rooftop jacuzzi"]
