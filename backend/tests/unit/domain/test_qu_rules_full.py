"""QU-правила на полном каталоге: демо-фразы, опечатки, транслит, отрицания, числа словами, must/nice."""

from dataclasses import replace

import pytest

from odin_api.domain.models import CatalogEntry
from odin_api.domain.qu_rules import base_condition, parse_rules
from odin_api.domain.qu_text import Hit, tokenize, translit

Q, ROOM, SEA, SUN = (
    ("quiet_side", "eq", True, None),
    ("quiet_room", "eq", True, None),
    ("sea_view", "eq", True, None),
    ("sunset_view", "eq", True, None),
)

MUST_CASES = [
    ("тихая сторона с видом на море", [Q, SEA]),
    ("тихая сторона с видом на закат недалеко от моря", [Q, SUN, ("walk_to_beach", "lte", 15, None)]),
    (
        "с собакой до 10 кг",
        [("pets_allowed", "eq", True, None), ("pets_allowed", "gte", 10, "max_weight_kg")],
    ),
    ("тихий нумер с видом на мроe", [ROOM, SEA]),
    ("tihaya storona s vidom na more", [Q, SEA]),
    ("zakat iz okna i bassein", [SUN, ("pool", "eq", True, None)]),
    ("quiet room с sea view", [ROOM, SEA]),
    ("не на шумной улице", [Q]),
    ("без стройки рядом", [("construction_nearby", "lte", 0, None)]),
    ("до центра пешком полчаса", [("walk_to_center", "lte", 30, None)]),
    ("до метро пять минут", [("walk_to_metro", "lte", 5, None)]),
    ("чистый воздух, индекс не выше 30", [("air_quality", "lte", 30, None)]),
    ("из аэропорта не дольше часа", [("airport_transfer", "lte", 60, None)]),
    ("какие номера выходят на закат", [SUN]),  # rooms_facing не поисковый признак
    ("рядом аптека", [("pharmacy_nearby", "lte", 300, None)]),  # B8: не night_pharmacy и не unmapped
    ("аптека рядом, тихо", [("pharmacy_nearby", "lte", 300, None), Q]),
    ("нужна ночная аптека", [("night_pharmacy", "lte", 800, None)]),
    ("аптека ночью", [("night_pharmacy", "lte", 800, None)]),
    # отрицание относится к признаку и через слово желания: «не хочу тусовки», «не хочу вид на море»
    ("не хочу тусовки рядом", [("nightlife_nearby", "gte", 300, None)]),
    ("не нужны ночные клубы", [("nightlife_nearby", "gte", 300, None)]),
    ("не хочу вид на море", [("sea_view", "eq", False, None)]),
    # «подальше/далеко от X» переворачивает направление расстояния, «не далеко» — оставляет близко
    ("подальше от метро", [("walk_to_metro", "gte", 7, None)]),
    ("подальше от пляжа", [("walk_to_beach", "gte", 15, None)]),
    ("отель далеко от центра", [("walk_to_center", "gte", 15, None)]),
    ("отель не рядом с метро", [("walk_to_metro", "gte", 7, None)]),
    ("не далеко от метро", [("walk_to_metro", "lte", 7, None)]),
    ("не хочу шумный район", [("nightlife_nearby", "gte", 300, None)]),
    # «не хочу шума от баров»: признак сам про тишину (синонимы-отрицания) — инверсии быть не должно
    ("не хочу шума от баров", [("night_leisure_noise", "lte", 45, None)]),
]


@pytest.mark.parametrize(("text", "must"), MUST_CASES)
def test_parse_rules_full_catalog_returns_expected_must(full_catalog, districts, text, must):
    parsed = parse_rules(text, full_catalog, districts)

    assert sorted((c.feature_code, c.op, c.value, c.detail) for c in parsed.must) == sorted(must)
    assert parsed.nice == []


@pytest.mark.parametrize(
    "text",
    [
        "обязательно тихо, а лучше ещё закат из окна",
        "тихо, лучше бы закат",
        "тихо, хорошо бы закат",
        "тихо, по возможности закат",
    ],
)
def test_parse_rules_nice_marker_moves_next_clause_to_nice(full_catalog, districts, text):
    parsed = parse_rules(text, full_catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["quiet_side"]
    assert [c.feature_code for c in parsed.nice] == ["sunset_view"]


def test_parse_rules_sea_view_phrase_does_not_hit_rooms_facing(full_catalog, districts):
    parsed = parse_rules("номер с видом на море", full_catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["sea_view"]


def test_nearby_relation_is_not_tied_to_one_wording(full_catalog, districts):
    parsed = parse_rules("кафе было близко", full_catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["cafe_nearby"]


def test_colloquial_suffix_uses_catalog_synonym_without_slang_dictionary(full_catalog, districts):
    parsed = parse_rules("кафешка рядом", full_catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["cafe_nearby"]


def test_translit_maps_digraphs():
    assert translit("zhara khorosho tsentr chisto shchit yakor") == "жара хорошо центр чисто щит якорь".replace(
        "якорь", "якор"
    )


def test_tokenize_number_words_become_numbers_with_units():
    assert [t.text for t in tokenize("полчаса")] == ["30", "минут"]
    assert [t.text for t in tokenize("час")] == ["1", "час"]
    assert [t.text for t in tokenize("пять минут")] == ["5", "минут"]


NEGATION_TABLE = [
    ("eq", True, None, "eq", False),
    ("eq", "low", None, "neq", "low"),
    ("lte", 15, None, "gte", 15),
    ("gte", 4, None, "lte", 4),
    ("lte", 0, "eq", "eq", 0),
]


@pytest.mark.parametrize(("op", "value", "neg_op", "want_op", "want_value"), NEGATION_TABLE)
def test_base_condition_negated_inverts_operator(full_catalog, op, value, neg_op, want_op, want_value):
    entry: CatalogEntry = next(e for e in full_catalog if e.code == "quiet_side")
    entry = replace(entry, **{"default_op": op, "default_value": value, "negation_op": neg_op})
    tokens = tokenize("не x")

    cond = base_condition(Hit(entry, [0, 1], negated=True), tokens)

    assert (cond.op, cond.value) == (want_op, want_value)
