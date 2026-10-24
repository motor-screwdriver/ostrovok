"""Уверенность наблюдения = надёжность источника × качество метода × свежесть (см. catalog/trust.yaml)."""

import math
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

METHODS = ("hotelier", "official_dataset", "geo_compute", "osm_tag", "text_extract", "composite")


@dataclass(frozen=True)
class Trust:
    source_reliability: dict[str, float]
    method_quality: dict[str, float]
    method_priority: tuple[str, ...] = field(default=METHODS)
    default_source_reliability: float = 0.6
    conflict_min_confidence: float = 0.5
    known_min_confidence: float = 0.4
    agreement_cap: float = 0.99

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Trust":
        return cls(
            source_reliability=dict(raw["source_reliability"]),
            method_quality=dict(raw["method_quality"]),
            method_priority=tuple(raw.get("method_priority", METHODS)),
            default_source_reliability=raw.get("default_source_reliability", 0.6),
            conflict_min_confidence=raw.get("conflict_min_confidence", 0.5),
            known_min_confidence=raw.get("known_min_confidence", 0.4),
            agreement_cap=raw.get("agreement_cap", 0.99),
        )

    def reliability(self, source: str) -> float:
        return self.source_reliability.get(source, self.default_source_reliability)

    def priority(self, method: str) -> int:
        """Меньше — главнее. Неизвестный метод — в самом конце."""
        return self.method_priority.index(method) if method in self.method_priority else len(self.method_priority)


def age_days(observed_at: datetime, now: datetime) -> float:
    return (now - observed_at).total_seconds() / 86400


def freshness(age: float, ttl_days: int) -> float:
    """Экспоненциальный спад с полупериодом ttl_days. Будущее и ttl_days=0 — без спада."""
    if ttl_days <= 0 or age <= 0:
        return 1.0
    return math.exp(-math.log(2) * age / ttl_days)


def is_expired(age: float, ttl_days: int) -> bool:
    """Ровно на границе TTL наблюдение ещё действует; ttl_days=0 — не устаревает."""
    return ttl_days > 0 and age > ttl_days


def clamp01(x: float) -> float:
    return min(1.0, max(0.0, x))


def confidence(trust: Trust, source: str, method: str, observed_at: datetime, now: datetime, ttl_days: int) -> float:  # noqa: PLR0917
    base = trust.reliability(source) * trust.method_quality.get(method, 0.0)
    return clamp01(base * freshness(age_days(observed_at, now), ttl_days))
