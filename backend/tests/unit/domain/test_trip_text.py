"""Месяц или сезон в тексте запроса → даты поездки (ближайшие, не в прошлом)."""

from datetime import date

from odin_api.domain.trip_text import trip_in_text, without_trip_words

TODAY = date(2026, 10, 27)


def test_month_with_preposition_is_the_nearest_whole_month() -> None:
    aug = trip_in_text("тихий отель у моря в августе", TODAY)

    assert aug is not None and (aug.date_from, aug.date_to) == (date(2027, 8, 1), date(2027, 8, 31))
    nov = trip_in_text("в ноябре без круизных толп", TODAY)
    assert nov is not None and nov.months() == (11,) and nov.date_from.year == 2026


def test_two_months_and_seasons() -> None:
    summer = trip_in_text("летом, чтобы мало медуз", TODAY)
    winter = trip_in_text("зимой рядом с парком", TODAY)
    two = trip_in_text("в июле или августе", TODAY)

    assert summer is not None and summer.months() == (6, 7, 8)
    assert winter is not None and winter.months() == (12, 1, 2) and winter.date_to == date(2027, 2, 28)
    assert two is not None and two.months() == (7, 8)


def test_no_month_or_bare_month_word_is_no_trip() -> None:
    assert trip_in_text("тихий номер с видом на закат", TODAY) is None
    assert trip_in_text("отель на улице 1 мая", TODAY) is None
    assert trip_in_text("в магазин рядом", TODAY) is None


def test_trip_words_leave_unmapped() -> None:
    from odin_api.domain.trip_text import without_trip_words

    assert without_trip_words(["в декабре", "летом", "в июле или августе"]) == []
    assert without_trip_words(["отель в готическом квартале в январе"]) == ["отель в готическом квартале"]
    assert without_trip_words(["рядом магазин"]) == ["рядом магазин"]  # «в магазин» — не месяц
    assert without_trip_words(["улица 1 мая"]) == ["улица 1 мая"]  # месяц без предлога — не даты


def test_trip_words_leave_unmapped_but_features_stay() -> None:
    from odin_api.domain.trip_text import without_trip_words

    assert without_trip_words(["поездка", "в декабре", "поедем летом"]) == []
    assert without_trip_words(["рядом ветеринар", "отпуск с собакой"]) == ["рядом ветеринар", "с собакой"]


def test_english_months_and_seasons() -> None:
    from odin_api.domain.trip_text import without_trip_words

    may = trip_in_text("no cruise crowds in May", TODAY)
    summer = trip_in_text("calm sea in summer", TODAY)

    assert may is not None and may.months() == (5,) and summer is not None and summer.months() == (6, 7, 8)
    assert trip_in_text("we may stay near the beach", TODAY) is None  # «may» без «in» — не месяц
    assert without_trip_words(["in may", "trip in the summer"]) == []


def test_english_for_month_is_trip_and_bare_month_leaves_unmapped() -> None:
    """«for august» — даты поездки; голый месяц в остатке — тоже даты, но «улица 1 мая» — название."""
    aug = trip_in_text("romantic hotel with sunset view for august", TODAY)

    assert aug is not None and aug.months() == (8,)
    assert without_trip_words(["august low", "for august", "august"]) == []
    assert without_trip_words(["улица 1 мая"]) == ["улица 1 мая"]  # месяц с цифрой — часть названия


def test_hotel_word_left_after_trip_words_is_not_unmapped():
    assert without_trip_words(["отель летом", "отель в августе", "номер в июле"]) == []
    assert without_trip_words(["тихий отель летом"]) == ["тихий отель"]
