"""Indoor scope, inflection, full unknown clauses and explicit hard filters."""

import pytest

from odin_api.domain.models import CatalogEntry
from odin_api.domain.qu_rules import parse_rules


@pytest.mark.parametrize(
    ("query", "codes", "unmapped"),
    [
        (
            "Отель с завтраком, парковкой, бассейном и тихим номером",
            {"breakfast", "parking", "pool", "quiet_room"},
            set(),
        ),
        (
            "Отель с завтраками, парковочными местами, бассейном и тихим номером",
            {"breakfast", "pool", "quiet_room"},
            {"парковочными местами"},
        ),
    ],
)
def test_known_amenities_and_catalog_matches_are_preserved(full_catalog, query, codes, unmapped):
    parsed = parse_rules(query, full_catalog, [])
    assert {c.feature_code for c in parsed.must} == codes
    assert set(parsed.unmapped) == unmapped


@pytest.mark.parametrize("query", ["Номер в тихой части отеля", "Хочу тишину в номере", "Тихий номер"])
def test_catalog_synonyms_determine_quiet_room_queries(full_catalog, query):
    parsed = parse_rules(query, full_catalog, [])
    assert [c.feature_code for c in parsed.must] == ["quiet_room"]


@pytest.mark.parametrize(
    ("query", "codes"),
    [
        ("Хочу отель с завтраками и парковочными местами", ["breakfast"]),
        ("Тихий номер, но рядом с метро", ["quiet_room", "walk_to_metro"]),
        ("Отель без бассейна и с парковкой", ["pool", "parking"]),
        ("До метро максимум 10 минут пешком", ["walk_to_metro"]),
        ("Можно с собакой весом 20 кг", ["pets_allowed", "pets_allowed"]),
        ("где оставить машину", ["parking"]),
        ("разрешены питомцы", ["pets_allowed"]),
        ("недалеко от станции метро", ["walk_to_metro"]),
    ],
)
def test_required_russian_queries(full_catalog, query, codes):
    parsed = parse_rules(query, full_catalog, [])
    assert [c.feature_code for c in parsed.must] == codes
    assert not parsed.unmapped or set(parsed.unmapped) <= {"парковочными местами"}
    if "без бассейна" in query:
        assert parsed.must[0].value is False
    if "20" in query:
        assert parsed.must[1].value == 20 and parsed.must[1].op == "gte"
    if "10" in query:
        assert parsed.must[0].value == 10


@pytest.mark.parametrize(
    "query", ["только с парковкой", "строго без бассейна", "обязательно не более 10 минут до метро"]
)
def test_only_explicit_hard_markers_make_filters(full_catalog, query):
    parsed = parse_rules(query, full_catalog, [])
    assert parsed.must and all(c.hard for c in parsed.must) and not parsed.unmapped
    plain = parse_rules("с парковкой и без бассейна", full_catalog, [])
    assert not any(c.hard for c in plain.must)


def test_quiet_request_does_not_swallow_an_independent_view_or_district(full_catalog, districts):
    parsed = parse_rules("Тихий номер с видом на море в Грасии", full_catalog, districts)
    assert [c.feature_code for c in parsed.must] == ["quiet_room", "sea_view"]
    assert parsed.location == "d:06" and not parsed.unmapped


def test_breakfast_included_is_a_separate_qualifier_of_the_same_condition(full_catalog):
    parsed = parse_rules("Завтраки включены", full_catalog, [])
    assert [(c.feature_code, c.detail, c.value) for c in parsed.must] == [
        ("breakfast", None, True),
        ("breakfast", "included", True),
    ]
    assert parsed.unmapped == []


def test_included_qualifier_uses_catalog_detail_not_feature_code():
    transfer = CatalogEntry(
        "transfer",
        "Трансфер",
        synonyms=("трансфер",),
        detail_keys=("included",),
    )
    parsed = parse_rules("Трансфер включён", [transfer], [])
    assert [(c.feature_code, c.detail, c.value) for c in parsed.must] == [
        ("transfer", None, True),
        ("transfer", "included", True),
    ]
    assert not parsed.unmapped
