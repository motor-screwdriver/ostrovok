from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from odin_mcp.domain.hours import is_open_at

TZ = ZoneInfo("Europe/Madrid")


def at(y, m, d, hh, mm=0):
    return datetime(y, m, d, hh, mm, tzinfo=TZ)


@pytest.mark.parametrize(
    ("expr", "moment", "expected"),
    [
        ("24/7", at(2026, 7, 4, 2), True),
        ("Mo-Su 20:00-04:00", at(2026, 7, 4, 2), True),  # через полночь
        ("Mo-Su 20:00-04:00", at(2026, 7, 4, 5), False),
        ("Mo-Fr 09:00-21:00", at(2026, 7, 4, 2), False),  # суббота ночью
        ("Jun-Sep Mo-Su 18:00-03:00; Oct-May off", at(2026, 7, 4, 2), True),  # сезон
        ("Jun-Sep Mo-Su 18:00-03:00; Oct-May off", at(2026, 12, 5, 2), False),
        ("Mo-Su 09:00-21:00; PH off", at(2026, 12, 25, 12), False),  # Рождество — праздник ES
        ("Mo-Su 09:00-21:00; PH off", at(2026, 12, 24, 12), True),
    ],
)
def test_is_open_at_known_rules(expr, moment, expected):
    assert is_open_at(expr, moment) is expected


@pytest.mark.parametrize("expr", ["garbage!!", "", "   ", None, "Mo-Fr 25:00-26:99", "unknown"])
def test_is_open_at_unparseable_or_unknown_returns_none(expr):
    assert is_open_at(expr, at(2026, 7, 4, 2)) is None
