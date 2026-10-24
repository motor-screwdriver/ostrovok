"""Детерминированный экстрактор: es/ca/en/ru, отрицания, конфликты, цитаты."""

import pytest

from odin_mcp.domain.keywords import extract_keywords
from odin_mcp.domain.quotes import quote_in_text


def one(text, code):
    items = extract_keywords(text, [code])
    return (items[0]["value"], items[0]["quote"]) if items else None


@pytest.mark.parametrize(
    ("text", "code", "value"),
    [
        ("Breakfast buffet is served every morning.", "breakfast", True),
        ("Desayuno incluido en todas las tarifas.", "breakfast", True),
        ("Esmorzar buffet disponible cada matí.", "breakfast", True),
        ("Завтрак шведский стол включён в стоимость.", "breakfast", True),
        ("Sin desayuno en las habitaciones económicas.", "breakfast", False),
        ("No breakfast is offered.", "breakfast", False),
        ("Our outdoor swimming pool is open all summer.", "pool", True),
        ("Disfruta de nuestra piscina en la azotea.", "pool", True),
        ("В отеле есть бассейн на крыше.", "pool", True),
        ("There is no pool at the hotel.", "pool", False),
        ("Sin piscina pero con terraza.", "pool", False),
        ("Rooftop bar with views of Sagrada Familia.", "rooftop", True),
        ("Terraza en la azotea con vistas, solo para huéspedes.", "rooftop", True),
        ("Терраса на крыше доступна для гостей.", "rooftop", True),
        ("Pets are welcome in our hotel.", "pets_allowed", True),
        ("No pets allowed.", "pets_allowed", False),
        ("Pets are not allowed in the rooms.", "pets_allowed", False),
        ("Se admiten mascotas bajo petición.", "pets_allowed", True),
        ("Мы принимаем с животными.", "pets_allowed", True),
        ("Не принимаем животных.", "pets_allowed", False),
    ],
)
def test_boolean_features(text, code, value):
    got = one(text, code)

    assert got is not None and got[0] is value and quote_in_text(got[1], text)


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("Nice rooms near the beach.", "pool"),
        ("Close to the best cafes for breakfast.", "breakfast"),  # упоминание, не предложение
        ("No smoking, but pets are welcome.", "pool"),
        ("Pets welcome. No pets allowed in the restaurant? Pets are not allowed in rooms.", "pets_allowed"),  # конфликт
        ("Piscina municipal a 200 metros.", "pool"),
        ("", "breakfast"),
    ],
)
def test_nothing_or_conflict_gives_no_item(text, code):
    assert one(text, code) is None


def test_comma_blocks_negation_across_clauses():
    assert one("No smoking, but pets are welcome.", "pets_allowed")[0] is True


def test_building_history_is_the_sentence_itself():
    text = "Welcome. Our hotel occupies a modernista building by Domènech i Montaner. Nice rooms."

    value, quote = one(text, "building_history")

    assert value == quote == "Our hotel occupies a modernista building by Domènech i Montaner."


def test_long_sentence_quote_is_clipped_prefix_and_verified():
    text = "Breakfast is served " + "word " * 100 + "end."

    value, quote = one(text, "breakfast")

    assert value is True and len(quote) <= 200 and quote_in_text(quote, text)


def test_unknown_code_is_skipped():
    assert extract_keywords("Pets are welcome.", ["sea_view"]) == []
