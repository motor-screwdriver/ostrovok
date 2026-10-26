"""Каталог → срез QU, алиасы районов, человеческие подписи: точные значения (ловят подмену ключей и порогов)."""

import pytest

from odin_api.domain.districts import with_aliases
from odin_api.domain.entries import to_entry
from odin_api.domain.labels import format_details, format_months, format_number, unit_label
from odin_api.domain.models import CatalogEntry, District


def test_to_entry_full_spec_maps_every_field() -> None:
    spec = {
        "title_ru": "Тихая сторона",
        "value_schema": {
            "type": "number",
            "unit": "dB",
            "details_schema": {"properties": {"db": {}, "station": {}}},
        },
        "level": "facade",
        "query": {"synonyms_ru": ["тихо", "без шума"], "default_op": "lte", "default_value": 40, "negation_op": "gte"},
    }

    assert to_entry("quiet_side", spec) == CatalogEntry(
        code="quiet_side",
        title="Тихая сторона",
        value_type="number",
        unit="dB",
        level="facade",
        synonyms=("тихо", "без шума"),
        default_op="lte",
        default_value=40,
        negation_op="gte",
        detail_keys=("db", "station"),
    )


def test_to_entry_empty_spec_uses_documented_defaults() -> None:
    e = to_entry("x", {})

    assert (e.title, e.value_type, e.unit, e.level, e.synonyms) == ("x", "boolean", None, "hotel", ())
    assert (e.default_op, e.default_value, e.negation_op, e.detail_keys) == ("eq", True, None, ())


def test_to_entry_integral_float_default_becomes_int_but_fraction_stays() -> None:
    whole = to_entry("x", {"query": {"default_value": 15.0}}).default_value
    frac = to_entry("x", {"query": {"default_value": 2.5}}).default_value

    assert whole == 15 and isinstance(whole, int) and frac == 2.5


def test_to_entry_explicit_false_default_is_kept() -> None:
    assert to_entry("x", {"query": {"default_value": False}}).default_value is False


def test_with_aliases_known_district_gets_russian_aliases_and_keeps_code_and_name() -> None:
    [d] = with_aliases([District("D2", "Gràcia")])

    assert (d.code, d.name, d.aliases) == ("D2", "Gràcia", ("грасия",))


def test_with_aliases_article_is_stripped_into_extra_alias() -> None:
    [barceloneta, plain] = with_aliases([District("D3", "La Barceloneta"), District("D4", "Nou Barris")])

    assert barceloneta.aliases == ("барселонета", "barceloneta")
    assert plain.aliases == ("ноу баррис",)


@pytest.mark.parametrize(("name", "bare"), [("L'Example", "example"), ("Els Pins", "pins")])
def test_with_aliases_unknown_district_with_article_has_only_bare_name(name, bare) -> None:
    assert with_aliases([District("D", name)])[0].aliases == (bare,)


def test_with_aliases_unknown_district_without_article_has_no_aliases() -> None:
    assert with_aliases([District("D", "Atlantis")])[0].aliases == ()


@pytest.mark.parametrize(("x", "text"), [(15.0, "15"), (2.5, "2,5"), (100.0, "100"), (0.0, "0"), (7, "7")])
def test_format_number_drops_trailing_zeros(x, text) -> None:
    assert format_number(x) == text


@pytest.mark.parametrize(
    ("details", "expected"),
    [
        ({"db": 44.5, "fee_eur_per_night": 15.0}, ["ночью 44,5 дБ", "15 €/ночь"]),
        ({"distance_m": 120, "max_weight_kg": 8}, ["120 м", "до 8 кг"]),
        ({"crosses_major_road": True}, ["через магистраль"]),
        ({"crosses_major_road": False}, []),
        ({"months": [5, 6, 8]}, ["месяцы май, июнь, август"]),
        ({"months": []}, []),
        ({"months": ["май"]}, []),
        ({"db": True, "station": {"a": 1}, "beach": ["x"], "category": None}, []),
        ({"unknown_key": 5}, []),
    ],
)
def test_format_details_known_keys_only(details, expected) -> None:
    assert format_details(details) == expected


@pytest.mark.parametrize(
    ("floor", "expected"),
    [(1, "запад, с 1-го этажа"), (5, "запад, с 5-го этажа"), (0, "запад"), (True, "запад"), (None, "запад")],
)
def test_unit_label_floor_edges(floor, expected) -> None:
    assert unit_label("facade", "запад", {"from_floor": floor}) == expected


def test_unit_label_hotel_level_has_no_label() -> None:
    assert unit_label("hotel", "отель", {"from_floor": 3}) is None


@pytest.mark.parametrize(
    ("months", "expected"),
    [
        ([3, 4, 5], "март–май"),
        ([3, 8, 10], "март, август, октябрь"),  # разрыв не превращается в «3–10»
        ([3, 4, 5, 8, 9, 10], "март–май, август–октябрь"),
        ([5, 3, 4, 4], "март–май"),
        ([11, 12, 1], "ноябрь–январь"),
        (list(range(1, 13)), "круглый год"),
        ([7], "июль"),
        ([0, 13, True], None),
        ("май", None),
    ],
)
def test_format_months_never_invents_range(months, expected) -> None:
    assert format_months(months) == expected


def test_months_in_details() -> None:
    assert format_details({"months": [3, 8, 10]}) == ["месяцы март, август, октябрь"]
