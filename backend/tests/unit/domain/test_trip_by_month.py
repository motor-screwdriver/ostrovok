"""Помесячные ряды признаков (details.by_month) на датах поездки: пляжи, душные ночи, круизы, пыльца."""

from datetime import date

from odin_api.domain.models import UnitValue
from odin_api.domain.trip import Trip, for_trip

AUG = Trip(date(2026, 8, 3), date(2026, 8, 10))
JUL_AUG = Trip(date(2026, 7, 25), date(2026, 8, 5))
JAN = Trip(date(2026, 1, 10), date(2026, 1, 15))


def value(by_month: list[float | None], v: float = 63.0) -> UnitValue:
    return UnitValue(unit_id="u", level="hotel", label="отель", feature_code="beach_calm_sea", value=v,
                     details={"by_month": by_month, "beach": "Llevant"}, confidence=0.8, status="known")  # fmt: skip


SEASON: list[float | None] = [None] * 5 + [70.0, 60.0, 50.0, 65.0] + [None] * 3


def test_trip_month_replaces_yearly_value() -> None:
    aug = for_trip(value(SEASON), AUG)

    assert aug.value == 50.0 and aug.details["trip_value"] == 50.0 and aug.details["trip_months"] == [8]
    assert aug.details["beach"] == "Llevant"  # прочие детали сохраняются


def test_trip_over_two_months_averages_them() -> None:
    assert for_trip(value(SEASON), JUL_AUG).value == 55.0


def test_trip_without_data_in_its_months_is_unknown_not_yearly() -> None:
    jan = for_trip(value(SEASON), JAN)

    assert (jan.value, jan.status, jan.details["knowledge_status"]) == (None, "unknown", "no_data_for_trip_months")


def test_without_trip_or_series_value_is_unchanged() -> None:
    plain = value(SEASON)

    assert for_trip(plain, None) is plain
    broken = value([1.0, 2.0])  # не 12 месяцев — не ряд
    assert for_trip(broken, AUG) is broken
