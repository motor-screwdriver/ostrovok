"""Порт часов: время только отсюда, в тестах — FixedClock."""

from datetime import UTC, datetime, timedelta
from typing import Protocol


class Clock(Protocol):
    def now(self) -> datetime: ...


class SystemClock:
    def __init__(self, offset: timedelta = timedelta(0)) -> None:
        self.offset = offset  # CLOCK_OFFSET_DAYS: сдвиг для e2e-сценария актуализации

    def now(self) -> datetime:
        return datetime.now(UTC) + self.offset


class FixedClock:
    def __init__(self, at: datetime) -> None:
        self.at = at

    def now(self) -> datetime:
        return self.at

    def advance(self, delta: timedelta) -> None:
        self.at += delta
