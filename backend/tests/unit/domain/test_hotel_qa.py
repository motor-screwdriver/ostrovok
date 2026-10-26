"""Детерминированный фолбэк «агента по отелю»: подбор фактов по словам вопроса."""

from odin_api.domain.hotel_qa import fallback_answer, matched_facts

FACTS = [
    {"feature_code": "quiet_side", "title": "Тихая сторона", "value": True, "value_unit": None, "status": "known"},
    {"feature_code": "walk_to_beach", "title": "Пешком до пляжа", "value": 12, "value_unit": "min", "status": "known"},
    {"feature_code": "sea_view", "title": "Вид на море", "value": None, "value_unit": None, "status": "unknown"},
]


def test_matched_facts_stem_and_typo():
    codes = [f["feature_code"] for f in matched_facts("тихо ли в отеле?", FACTS)]
    assert codes == ["quiet_side"]

    codes = [f["feature_code"] for f in matched_facts("сколька идти до пляжа", FACTS)]  # опечатка
    assert codes == ["walk_to_beach"]


def test_matched_facts_ignores_stop_words_and_empty_question():
    assert matched_facts("какой как где", FACTS) == []
    assert matched_facts("", FACTS) == []


def test_fallback_answer_lists_values():
    text, found = fallback_answer("тихая сторона и пляж пешком", FACTS)

    assert "Тихая сторона: да" in text and "Пешком до пляжа: 12 мин" in text
    assert [f["feature_code"] for f in found] == ["quiet_side", "walk_to_beach"]


def test_fallback_answer_honest_when_no_match():
    text, found = fallback_answer("есть ли спа?", FACTS)

    # подсказываем только известное: вид на море без данных в список не попадает
    assert found == [] and "данных по отелю нет" in text
    assert "Тихая сторона" in text and "Вид на море" not in text
