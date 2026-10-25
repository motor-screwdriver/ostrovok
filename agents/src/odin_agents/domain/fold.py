"""Свёртка наблюдений признака по юниту в итоговое значение (feature_values)."""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from odin_agents.domain.trust import Trust, age_days, freshness, is_expired

Scalar = bool | int | float | str | None
EPS = 1e-9
RECHECK_UNKNOWN_DAYS = 7  # через сколько перепроверять unknown (временный сбой источника не должен быть навсегда)


@dataclass(frozen=True)
class Obs:
    id: str
    value: Scalar
    source: str
    method: str
    confidence: float  # уверенность на момент observed_at
    observed_at: datetime
    details: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Folded:
    value: Scalar
    details: dict[str, Any]
    confidence: float
    status: str  # known | unknown | conflict | stale
    has_conflict: bool
    conflict: dict[str, Any] | None
    observation_ids: list[str]
    next_check_at: datetime | None
    method: str = ""  # метод победившего наблюдения (hotelier → факт знает только отельер)


@dataclass(frozen=True)
class _Scored:
    obs: Obs
    conf: float  # уверенность сейчас (с учётом свежести)
    expired: bool


def is_number(v: object) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool)


def same_value(a: object, b: object) -> bool:
    """True не равно 1: булевы сравниваются только с булевыми."""
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    return a == b


def agree(a: Scalar, b: Scalar, tolerance: float) -> bool:
    if is_number(a) and is_number(b):
        return abs(float(a) - float(b)) <= tolerance + EPS  # type: ignore[arg-type]
    return same_value(a, b)


def _rank(trust: Trust) -> Any:
    return lambda s: (s.expired, trust.priority(s.obs.method), -s.conf, -s.obs.observed_at.timestamp(), s.obs.id)


def _contenders(pool: list[_Scored], trust: Trust) -> list[_Scored]:
    """Кто участвует в конфликте. Свежий ответ отельера главнее всего (ТЗ 5.3): спора нет,
    расхождение с официальным датасетом уходит в details.disagrees_with."""
    if pool[0].obs.method == "hotelier":
        return [pool[0]]
    return [s for s in pool if s.conf >= trust.conflict_min_confidence]


def _disagreements(win: _Scored, pool: list[_Scored], trust: Trust, tolerance: float) -> list[dict[str, Any]]:
    """Сильные свежие наблюдения официального датасета, с которыми не согласен победивший отельер."""
    if win.obs.method != "hotelier":
        return []
    rest = (s for s in pool if s.obs.method == "official_dataset" and s.conf >= trust.conflict_min_confidence)
    return [_conflict_view([s])["values"][0] for s in rest if not agree(s.obs.value, win.obs.value, tolerance)]


def latest_per_source(observations: Sequence[Obs]) -> list[Obs]:
    """Повторные сборы одного источника — не подтверждения: остаётся последнее наблюдение на (источник, метод)."""
    last: dict[tuple[str, str], Obs] = {}
    for o in observations:
        key = ("hotel_website" if o.source.startswith(("hotel_website", "provided_text")) else o.source, o.method)
        cur = last.get(key)
        if cur is None or _observation_order(o) > _observation_order(cur):
            last[key] = o
    return list(last.values())


def _observation_order(obs: Obs) -> tuple[datetime, float, str]:
    # Категории одной страницы — один источник, а не независимые подтверждения.
    return obs.observed_at, obs.confidence if obs.source.startswith(("hotel_website", "provided_text")) else 0, obs.id


def _details(win: _Scored, fresh: list[_Scored], trust: Trust, tolerance: float) -> dict[str, Any]:
    details = {k: v for k, v in win.obs.details.items() if k != "disagrees_with"}
    if disagrees := _disagreements(win, fresh, trust, tolerance):
        details["disagrees_with"] = disagrees  # прозрачность: отельер главнее, но датасет думал иначе
    return details


def _has_conflict(contenders: Sequence[_Scored], tolerance: float) -> bool:
    return any(
        not agree(a.obs.value, b.obs.value, tolerance) for i, a in enumerate(contenders) for b in contenders[i + 1 :]
    )


def _conflict_view(contenders: Sequence[_Scored]) -> dict[str, Any]:
    values = [
        {
            "value": s.obs.value,
            "source": s.obs.source,
            "method": s.obs.method,
            "confidence": round(s.conf, 4),
            "observation_id": s.obs.id,
        }
        for s in contenders
    ]
    return {"values": values}


def _unknown(observations: Sequence[Obs], ttl_days: int, now: datetime) -> Folded:
    """Значения нет: next_check_at = now + короткий интервал (не больше ttl), чтобы refresh собрал заново."""
    days = RECHECK_UNKNOWN_DAYS if ttl_days <= 0 else min(RECHECK_UNKNOWN_DAYS, ttl_days)
    ids = sorted(o.id for o in observations)
    return Folded(None, {}, 0.0, "unknown", False, None, ids, now + timedelta(days=days))


def fold(observations: Sequence[Obs], *, tolerance: float, ttl_days: int, trust: Trust, now: datetime) -> Folded:
    known = [o for o in latest_per_source(observations) if o.value is not None]  # null = «источник не знает»
    if not known:
        return _unknown(observations, ttl_days, now)
    scored = []
    for o in known:
        age = age_days(o.observed_at, now)
        scored.append(_Scored(o, o.confidence * freshness(age, ttl_days), is_expired(age, ttl_days)))
    pool = sorted(scored, key=_rank(trust))  # свежие раньше устаревших; устаревшие лишь подтверждают
    fresh = [s for s in pool if not s.expired]
    win = pool[0]
    support = [s for s in pool if agree(s.obs.value, win.obs.value, tolerance)]
    if win.obs.method == "hotelier":  # более старые ответы отельера не подтверждают и не спорят
        support = [s for s in support if s.obs.method != "hotelier" or s is win]
    conf = min(trust.agreement_cap, 1 - math.prod(1 - s.conf for s in support))
    contenders = _contenders(fresh, trust) if fresh else []
    conflict = _has_conflict(contenders, tolerance)
    if not fresh:
        status = "stale"
    elif conflict:
        status = "conflict"
    else:
        status = "known" if conf >= trust.known_min_confidence else "unknown"
    next_check = None if ttl_days <= 0 else max(s.obs.observed_at for s in support) + timedelta(days=ttl_days)
    return Folded(
        value=win.obs.value,
        details=_details(win, fresh, trust, tolerance),
        confidence=conf,
        status=status,
        has_conflict=conflict,
        conflict=_conflict_view(contenders) if conflict else None,
        observation_ids=sorted(s.obs.id for s in support),
        next_check_at=next_check,
        method=win.obs.method,
    )
