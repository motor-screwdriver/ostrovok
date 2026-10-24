import pytest

from odin_agents.application.answer_rules import parse_answer

PETS = {"allowed": "boolean", "species": "list[string]", "max_weight_kg": "number", "fee_eur_per_night": "number"}


@pytest.mark.parametrize(
    ("text", "value", "details"),
    [
        (
            "Да, но только собаки до 8 кг, 15 € в сутки.",
            True,
            {"species": ["dog"], "max_weight_kg": 8, "fee_eur_per_night": 15},
        ),
        ("Нет, к сожалению, животных не принимаем.", False, {}),
        ("Принимаем кошек и собак, 20 евро", True, {"species": ["dog", "cat"], "fee_eur_per_night": 20}),
        ("Только кошек до 5,5 кг", True, {"species": ["cat"], "max_weight_kg": 5.5}),
        ("ДА!", True, {}),
    ],
)
def test_parse_answer_pets_extracts_value_and_details(text, value, details) -> None:
    r = parse_answer(text, PETS, "allowed")

    assert (r["understood"], r["value"], r["details"]) == (True, value, details)


@pytest.mark.parametrize(
    "text", ["Не знаю", "Ну, смотря какая собака…", "Сложно сказать, надо уточнить", "Сколько стоит парковка?", ""]
)
def test_parse_answer_vague_or_offtopic_is_not_understood_and_has_no_details(text) -> None:
    r = parse_answer(text, PETS, "allowed")

    assert (r["understood"], r["value"], r["details"]) == (False, None, {})
    assert r["note"]


@pytest.mark.parametrize(
    ("text", "floor"),
    [
        ("Да, видно с 5-го этажа", 5),
        ("Да, начиная с 7 этажа", 7),
        ("Да, на 3-м этаже уже видно", 3),
        ("Да, видно", None),
    ],
)
def test_parse_answer_floor_forms(text, floor) -> None:
    r = parse_answer(text, {"visible": "boolean", "from_floor": "integer"}, "visible")

    assert (r["value"], r["details"].get("from_floor")) == (True, floor)


def test_parse_answer_rooms_range_with_en_dash_is_normalised() -> None:
    r = parse_answer(
        "Закат видно из номеров 501–510", {"visible": "boolean", "from_floor": "integer", "rooms": "string"}, "visible"
    )

    assert r["fields"]["rooms"] == "501-510" and r["value"] is True


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Да, на этой стороне тихо, окна во двор", True),
        ("Нет, ночью шумно, слышно улицу", False),
        ("Не слышно ничего", True),
    ],
)
def test_parse_answer_quiet_phrases(text, value) -> None:
    assert parse_answer(text, {"quiet": "boolean", "note": "string"}, "quiet")["value"] is value


@pytest.mark.parametrize(
    ("text", "topic", "value"),
    [
        ("Бассейн есть, сауны нет", ["Бассейн"], True),
        ("Бассейн есть, сауны нет", ["Сауна", "сауна в отеле"], False),
        ("Сауны нет, зато бассейн есть", ["Бассейн"], True),
        ("Сауны нет, зато бассейн есть", ["Сауна"], False),
        ("Да, спа у нас есть, а парковки нет", ["Парковка"], False),
        ("Парковки нет, но можно оставить рядом на улице", ["Парковка"], False),
        ("Нет, сауны у нас нет", ["Сауна"], False),
        ("Да", ["Сауна"], True),  # про тему ничего не сказано — общий ответ
    ],
)
def test_parse_answer_negation_belongs_to_asked_feature(text, topic, value) -> None:
    r = parse_answer(text, {"available": "boolean"}, "available", topic)

    assert r["value"] is value
