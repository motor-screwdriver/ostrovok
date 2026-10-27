"""Даты поездки: месяцы поездки и сезонность признаков (details.months, помесячные ряды by_month и temp_c)."""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import Any

from odin_api.domain.models import UnitValue


@dataclass(frozen=True)
class Trip:
    date_from: date
    date_to: date

    def months(self) -> tuple[int, ...]:
        """Месяцы, которых коснулась поездка, по порядку (не больше 12)."""
        out: list[int] = []
        day = self.date_from.replace(day=1)
        while day <= self.date_to and len(out) < 12:
            out.append(day.month)
            day = (day + timedelta(days=32)).replace(day=1)
        return tuple(dict.fromkeys(out))

    def label(self) -> str:
        a, b = self.date_from, self.date_to
        return f"{a:%d.%m}" if a == b else f"{a:%d.%m}–{b:%d.%m}"


def make_trip(date_from: str | None, date_to: str | None) -> Trip | None:
    """Одна дата — поездка на один день; нет обеих — нет поездки; даты перепутаны — меняем местами."""
    if not (date_from or date_to):
        return None
    start = date.fromisoformat(date_from or date_to or "")
    end = date.fromisoformat(date_to or date_from or "")
    return Trip(min(start, end), max(start, end))


def _months_list(details: dict[str, Any]) -> set[int] | None:
    raw = details.get("months")
    if not isinstance(raw, list):
        return None
    return {m for m in raw if isinstance(m, int) and not isinstance(m, bool) and 1 <= m <= 12}


def season_share(details: dict[str, Any], trip: Trip) -> float | None:
    """Доля месяцев поездки, когда признак «работает» (details.months); None — признак не сезонный."""
    months = _months_list(details)
    if months is None:
        return None
    mine = trip.months()
    return sum(m in months for m in mine) / len(mine)


def _series(raw: Any) -> list[float | None] | None:
    """12 значений по месяцам с января; пропуск (None) — нет данных за месяц (у пляжа зимой нет сводок)."""
    if not isinstance(raw, list) or len(raw) != 12:
        return None
    if not all(x is None or (isinstance(x, int | float) and not isinstance(x, bool)) for x in raw):
        return None
    return [None if x is None else float(x) for x in raw]


def for_trip(value: UnitValue, trip: Trip | None) -> UnitValue:
    """Помесячный ряд (details.by_month, у климата — details.temp_c) → значение за месяцы поездки; прочее как есть.

    Нет данных ни за один месяц поездки (купальный сезон, а поездка в январе) — значение неизвестно, а не годовое."""
    if trip and value.feature_code == "events_on_dates":
        return _dated_events(value, trip)
    key = "by_month" if _series(value.details.get("by_month")) is not None else "temp_c"
    series = _series(value.details.get(key))
    if trip is None or series is None or value.status == "unknown":
        return value
    known = [x for m in trip.months() if (x := series[m - 1]) is not None]
    months = list(trip.months())
    if not known:
        missing = {"knowledge_status": "no_data_for_trip_months", "trip_months": months}
        return replace(value, value=None, confidence=0.0, status="unknown", details=missing)
    mean = round(sum(known) / len(known), 1)
    trip_key = "trip_temp_c" if key == "temp_c" else "trip_value"
    return replace(value, value=mean, details={**value.details, "trip_months": months, trip_key: mean})


def _dated_events(value: UnitValue, trip: Trip) -> UnitValue:
    start, end = value.details.get("date_from"), value.details.get("date_to")
    exact = (start, end) == (trip.date_from.isoformat(), trip.date_to.isoformat())
    covered_zero = (
        isinstance(start, str)
        and isinstance(end, str)
        and value.value == 0
        and start <= trip.date_from.isoformat() <= trip.date_to.isoformat() <= end
    )
    if exact or covered_zero:
        return value
    return replace(
        value,
        value=None,
        confidence=0.0,
        status="unknown",
        observation_ids=(),
        details={"knowledge_status": "dates_not_collected", "trip_dates": trip.label()},
    )
