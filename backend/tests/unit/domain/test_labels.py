"""Значения признаков в тексте объяснения: enum каталога по-русски, как во фронтенде."""

from odin_api.domain.labels import format_value


def test_enum_values_are_russian_and_unknown_strings_stay() -> None:
    assert format_value("low", None) == "низкая"
    assert format_value("excellent", None) == "отличное"
    assert format_value("501–510", None) == "501–510"
