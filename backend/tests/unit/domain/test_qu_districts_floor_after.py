"""Русские названия кварталов по реальным именам из БД и «этаж не ниже N» (число после слова «этаж»)."""

from pathlib import Path

import pytest
from odin_common.catalog import load_catalog

from odin_api.domain.districts import with_aliases
from odin_api.domain.entries import to_entry
from odin_api.domain.models import District
from odin_api.domain.qu_rules import parse_rules

CATALOG_DIR = next(p / "catalog" / "features" for p in Path(__file__).resolve().parents if (p / "catalog").is_dir())
DISTRICTS = with_aliases(
    [
        District("b:002", "el Barri Gòtic"),
        District("b:068", "el Poblenou"),
        District("b:004", "Sant Pere, Santa Caterina i la Ribera"),
        District("d:06", "Gràcia"),
    ]
)


@pytest.fixture(scope="module")
def entries() -> list:
    codes = {"sea_view", "pool"}
    return [to_entry(s.code, s.model_dump(mode="json")) for s in load_catalog(CATALOG_DIR) if s.code in codes]


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("отель в готическом квартале", "b:002"),
        ("Готический квартал", "b:002"),
        ("в районе Побленоу", "b:068"),
        ("отель в Борне", "b:004"),
        ("отель в Грасии", "d:06"),
    ],
)
def test_russian_district_names_match_db_names(entries, text, code):
    parsed = parse_rules(text, entries, DISTRICTS)

    assert parsed.location == code
    assert parsed.unmapped == []


@pytest.mark.parametrize(
    ("text", "lo", "hi"),
    [("этаж не ниже 7", 7, None), ("этаж выше 5", 6, None), ("этаж до 3", None, 3), ("этаж от 4 с бассейном", 4, None)],
)
def test_number_after_the_word_floor(entries, text, lo, hi):
    parsed = parse_rules(text, entries, [])

    assert parsed.unit_filter is not None
    assert (parsed.unit_filter.floor_from, parsed.unit_filter.floor_to) == (lo, hi)
    assert parsed.unmapped == []


@pytest.fixture(scope="module")
def full() -> list:
    return [to_entry(s.code, s.model_dump(mode="json")) for s in load_catalog(CATALOG_DIR)]


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("wifi быстрый", "wifi_speed"),
        ("не хочу рядом с клубами", "quiet_side"),
        ("доступ для инвалидов", "accessible_rooms"),
        ("городской wifi", "city_wifi_nearby"),
    ],
)
def test_catalog_synonyms_pick_the_right_feature(full, text, code):
    parsed = parse_rules(text, full, [])

    assert [c.feature_code for c in parsed.must] == [code]
    assert parsed.unmapped == []


def test_free_hotel_wifi_is_not_the_city_hotspot_feature(full):
    parsed = parse_rules("бесплатный вайфай", full, [])

    assert not parsed.must


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("где поменьше туристов", "tourist_crowd"),
        ("hotel not near nightclubs", "quiet_side"),
        ("family hotel with playground", "kids_playground"),
        ("кроме шумных улиц", "quiet_side"),
    ],
)
def test_english_and_colloquial_synonyms(full, text, code):
    parsed = parse_rules(text, full, [])

    assert code in [c.feature_code for c in parsed.must]
    assert parsed.unmapped == []


def test_english_filler_is_dropped_from_unmapped_even_without_translit(full):
    parsed = parse_rules("hotel with sunset view from high floor", full, [])

    assert parsed.unmapped == []


def test_question_and_away_words_are_not_feature_requests(full):
    """«как далеко до центра», «не далеко от метро» — вопрос/уточнение, а не заявка на признак
    и не желание жить далеко: направление остаётся «близко» по умолчанию."""
    parsed = parse_rules("как далеко до центра", full, [])
    assert parsed.unmapped == [] and [(c.feature_code, c.op) for c in parsed.must] == [("walk_to_center", "lte")]

    parsed = parse_rules("отель не далеко от метро", full, [])
    assert parsed.unmapped == [] and [(c.feature_code, c.op) for c in parsed.must] == [("walk_to_metro", "lte")]

    parsed = parse_rules("насколько далеко до пляжа", full, [])
    assert parsed.unmapped == [] and [(c.feature_code, c.op) for c in parsed.must] == [("walk_to_beach", "lte")]


def test_service_words_about_list_actions_are_not_feature_requests(full):
    """«сравни отели», «рейтинг отелей» — действие со списком, а не заявка на новый признак."""
    for text, code in [
        ("сравни отели у моря", "walk_to_beach"),
        ("рейтинг отелей у моря", "walk_to_beach"),
        ("посоветуй тихий отель", "quiet_side"),
        ("покажи отели с видом на море", "sea_view"),
    ]:
        parsed = parse_rules(text, full, [])

        assert parsed.unmapped == [] and [c.feature_code for c in parsed.must] == [code], text
