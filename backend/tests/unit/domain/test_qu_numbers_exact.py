"""QU: числа и единицы — оператор, значение с учётом единицы, поле details и цитата-источник."""

import pytest

from odin_api.domain.qu_rules import parse_rules


def cond_of(text, catalog, districts, code):
    parsed = parse_rules(text, catalog, districts)
    [c] = [c for c in [*parsed.must, *parsed.nice] if c.feature_code == code and (c.detail or c.op != "eq")]
    return c.op, c.value, c.detail, c.source_text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("не меньше 5 минут до пляжа", ("gte", 5, None, "не меньше 5 минут")),
        ("от 5 минут до пляжа", ("gte", 5, None, "от 5 минут")),
        ("10 минут до пляжа", ("lte", 10, None, "10 минут")),  # число в начале фразы, без «до»
        ("за 15 минут до пляжа", ("lte", 15, None, "за 15 минут")),
        ("максимум 7 минут до пляжа", ("lte", 7, None, "максимум 7 минут")),
        ("не дольше 20 минут до пляжа", ("lte", 20, None, "не дольше 20 минут")),
        ("в пределах 12 минут от пляжа", ("lte", 12, None, "в пределах 12 минут")),
        ("до пляжа 2 часа", ("lte", 120, None, "2 часа")),  # часы → минуты
        ("до пляжа 1.5 км", ("lte", 1500, "distance_m", "1.5 км")),  # километры → метры, поле details
        ("до пляжа не более 700 м", ("lte", 700, "distance_m", "не более 700 м")),
    ],
)
def test_parse_rules_number_with_unit_for_walk_to_beach(catalog, districts, text, expected) -> None:
    assert cond_of(text, catalog, districts, "walk_to_beach") == expected


def test_parse_rules_pet_weight_limit_flips_direction_and_cites_phrase(catalog, districts) -> None:
    assert cond_of("с собакой до 10 кг", catalog, districts, "pets_allowed") == (
        "gte", 10, "max_weight_kg", "до 10 кг"
    )  # fmt: skip


def test_parse_rules_pet_heavier_than_x_requires_hotel_limit_at_least_x(catalog, districts) -> None:
    assert cond_of("с собакой больше 5 кг", catalog, districts, "pets_allowed")[0] == "gte"


def test_parse_rules_number_without_unit_or_comparator_is_not_a_condition(catalog, districts) -> None:
    parsed = parse_rules("тихо 30", catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["quiet_side"]


def test_parse_rules_citation_text_of_plain_condition_is_the_matched_phrase(catalog, districts) -> None:
    parsed = parse_rules("тихо с видом на закат", catalog, districts)

    assert [c.source_text for c in parsed.must] == ["тихо", "видом на закат"]


def test_parse_rules_with_after_linking_word_stays_in_one_fragment(catalog, districts) -> None:
    parsed = parse_rules("тихая сторона с рядом парк", catalog, districts)

    assert parsed.unmapped == ["с рядом парк"]


def test_parse_rules_comma_with_separates_two_conditions(catalog, districts) -> None:
    parsed = parse_rules("тихо, с собакой", catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["quiet_side", "pets_allowed"] and parsed.unmapped == []
