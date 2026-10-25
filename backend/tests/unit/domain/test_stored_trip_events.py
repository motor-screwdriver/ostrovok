from datetime import date

from odin_api.domain.models import UnitValue
from odin_api.domain.trip import Trip, for_trip


def test_events_for_another_period_are_unknown_instead_of_misrepresented_as_current():
    stored = UnitValue(
        "u",
        "hotel",
        "отель",
        "events_on_dates",
        0,
        {"date_from": "2026-11-01", "date_to": "2026-11-08"},
        0.9,
        "known",
        ("o",),
    )
    assert for_trip(stored, Trip(date(2026, 11, 2), date(2026, 11, 3))).value == 0
    outside = for_trip(stored, Trip(date(2026, 12, 2), date(2026, 12, 3)))
    assert outside.status == "unknown" and outside.value is None and outside.observation_ids == ()


def test_positive_event_count_only_applies_to_exact_saved_period():
    stored = UnitValue(
        "u",
        "hotel",
        "отель",
        "events_on_dates",
        5,
        {"date_from": "2026-11-01", "date_to": "2026-11-08"},
        0.9,
        "known",
        ("o",),
    )
    exact = Trip(date(2026, 11, 1), date(2026, 11, 8))
    assert for_trip(stored, exact).value == 5
    assert for_trip(stored, Trip(date(2026, 11, 2), date(2026, 11, 3))).status == "unknown"
