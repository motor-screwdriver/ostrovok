"""Азимут заката/рассвета по месяцам (astral, 15-е число месяца)."""

from datetime import date
from typing import Literal

from astral import Observer
from astral.sun import azimuth, sunrise, sunset

SunEvent = Literal["sunset", "sunrise"]
# ponytail: опорный год фиксирован ради детерминизма; от года к году азимут меняется на доли градуса.
REFERENCE_YEAR = 2025


def sun_azimuths(lat: float, lon: float, event: SunEvent, months: list[int]) -> dict[int, float]:
    """Азимут солнца в момент события, градусы от севера по часовой. Полярный день/ночь — месяц пропущен."""
    obs = Observer(latitude=lat, longitude=lon)
    at = sunset if event == "sunset" else sunrise
    out: dict[int, float] = {}
    for m in months:
        try:
            out[m] = float(azimuth(obs, at(obs, date(REFERENCE_YEAR, m, 15))))
        except ValueError:
            continue
    return out
