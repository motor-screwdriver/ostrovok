"""Простой circuit breaker: closed → open после N ошибок подряд → half-open через T секунд → closed."""

from collections.abc import Callable
from typing import Literal

BreakerState = Literal["closed", "open", "half_open"]


class CircuitBreaker:
    def __init__(self, threshold: int, reset_after_s: float, monotonic: Callable[[], float]) -> None:
        self.threshold, self.reset_after_s, self._now = threshold, reset_after_s, monotonic
        self._failures = 0
        self._opened_at: float | None = None

    @property
    def state(self) -> BreakerState:
        if self._opened_at is None:
            return "closed"
        return "half_open" if self._now() - self._opened_at >= self.reset_after_s else "open"

    def allow(self) -> bool:
        # ponytail: в half-open пропускаем все запросы, а не один пробный; потолок — всплеск при восстановлении.
        return self.state != "open"

    def record_success(self) -> None:
        self._failures, self._opened_at = 0, None

    def record_failure(self) -> None:
        self._failures += 1
        if self.state == "half_open" or self._failures >= self.threshold:
            self._opened_at = self._now()
