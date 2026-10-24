"""Открыто ли заведение в момент времени по тегу OSM opening_hours (пакет opening-hours-py)."""

from datetime import datetime

from opening_hours import OpeningHours, State


def is_open_at(expr: str | None, at: datetime, country: str = "ES") -> bool | None:
    """True/False — открыто/закрыто; None — неизвестно (нет тега, мусорная строка, состояние unknown).

    `at` — aware datetime в часовом поясе заведения. Праздники (PH) берутся из календаря страны.
    """
    if not expr or not expr.strip():
        return None
    try:
        oh = OpeningHours(expr, timezone=at.tzinfo, country=country, auto_country=False, auto_timezone=False)  # type: ignore[arg-type]
        state, _comment = oh.state(at)
    except Exception:  # парсер бросает свои типы (SyntaxError/ParserError) — для нас это «неизвестно»
        return None
    if state == State.UNKNOWN:
        return None
    return bool(state == State.OPEN)
