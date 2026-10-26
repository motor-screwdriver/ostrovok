"""Requests keep every condition; dynamic clauses reuse their complete specification."""

import pytest

from odin_api.domain.entries import to_entry
from odin_api.domain.qu_rules import parse_rules


def stroller():
    return to_entry(
        "stroller_storage_room",
        {
            "title_ru": "Наличие запираемой комнаты для хранения детских колясок",
            "description_ru": "Есть ли в отеле отдельная запираемая комната, где можно хранить детские коляски",
            "query": {"synonyms_ru": ["детские коляски", "коляски"]},
        },
    )


def test_complete_equivalent_clause_reuses_stroller_without_fragments(catalog):
    parsed = parse_rules(
        "Есть ли в отеле отдельная запираемая комната для хранения детских колясок?", [*catalog, stroller()], []
    )
    assert [c.feature_code for c in parsed.must] == ["stroller_storage_room"]
    assert not parsed.unmapped


def test_missing_parking_is_a_preserved_independent_criterion(full_catalog):
    catalog = [c for c in full_catalog if c.code != "parking"]
    parsed = parse_rules("Отель с завтраком и парковкой", catalog, [])
    assert [c.feature_code for c in parsed.must] == ["breakfast"]
    assert parsed.unmapped == ["парковкой"]
    parking = to_entry("parking", {"title_ru": "Парковка", "query": {"synonyms_ru": ["парковка"]}})
    mapped = parse_rules("Отель с завтраком и парковкой", [*catalog, parking], [])
    assert {c.feature_code for c in mapped.must} == {"breakfast", "parking"}
    assert not mapped.unmapped


def test_unsupported_extra_condition_is_not_swallowed(catalog):
    parsed = parse_rules(
        "Есть ли бесплатная запираемая комната для хранения детских колясок?", [*catalog, stroller()], []
    )
    assert any("бесплатная" in text for text in parsed.unmapped)


def test_negative_and_nice_conditions_are_preserved(full_catalog):
    catalog = full_catalog
    parsed = parse_rules("Отель с парковкой, но без бассейна", catalog, [])
    assert next(c for c in parsed.must if c.feature_code == "pool").value is False
    assert not parsed.unmapped
    assert any(c.feature_code == "parking" for c in parsed.must)
    parsed = parse_rules("Отель с завтраком, желательно рядом с пляжем", catalog, [])
    assert [c.feature_code for c in parsed.must] == ["breakfast"]
    assert [c.feature_code for c in parsed.nice] == ["walk_to_beach"]


def test_nice_after_conjunction_does_not_weaken_previous_requirement(full_catalog):
    parsed = parse_rules("Отель с завтраком и желательно рядом с пляжем", full_catalog, [])
    assert [c.feature_code for c in parsed.must] == ["breakfast"]
    assert [c.feature_code for c in parsed.nice] == ["walk_to_beach"]


def test_prepositional_single_word_synonym_does_not_change_stroller_storage_to_accessibility(full_catalog):
    parsed = parse_rules("Комната для хранения детских колясок", full_catalog, [])
    assert not parsed.must and not parsed.nice
    assert parsed.unmapped == ["комната для хранения детских колясок"]
    accessible = parse_rules("отель с коляской", full_catalog, [])
    assert [c.feature_code for c in accessible.must] == ["accessible_rooms"]


def test_measure_description_is_consumed_only_when_its_constraint_is_understood(full_catalog):
    parsed = parse_rules("Можно с собакой весом 20 кг", full_catalog, [])
    assert not parsed.unmapped
    assert [(c.feature_code, c.detail, c.value) for c in parsed.must] == [
        ("pets_allowed", None, True),
        ("pets_allowed", "max_weight_kg", 20),
    ]
    unknown = parse_rules("Можно с чемоданом весом 20 кг", full_catalog, [])
    assert unknown.unmapped and not unknown.must


def test_metres_do_not_create_an_extra_metro_requirement(full_catalog):
    parsed = parse_rules("До пляжа 1000 метров", full_catalog, [])
    assert [(c.feature_code, c.detail, c.value) for c in parsed.must] == [("walk_to_beach", "distance_m", 1000)]
    assert not parsed.unmapped


@pytest.mark.parametrize("verb", ["дойти", "идти"])
def test_walking_verb_is_part_of_the_understood_route_not_a_new_requirement(full_catalog, verb):
    parsed = parse_rules(f"с видом на море, чтобы {verb} до пляжа за 10 минут", full_catalog, [])
    assert [(c.feature_code, c.value) for c in parsed.must] == [("sea_view", True), ("walk_to_beach", 10)]
    assert not parsed.unmapped


def test_walking_verb_does_not_swallow_an_unknown_destination(full_catalog):
    parsed = parse_rules("с видом на море, чтобы дойти до планетария за 10 минут", full_catalog, [])
    assert parsed.unmapped and any("планетария" in text for text in parsed.unmapped)
