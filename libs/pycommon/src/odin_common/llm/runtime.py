"""Ограниченные кэш и квоты бесплатного провайдера на процесс."""

import hashlib
import json
import math
from collections import OrderedDict, deque
from copy import deepcopy
from dataclasses import dataclass, replace
from datetime import UTC, datetime

from odin_common.clock import Clock
from odin_common.llm.types import LLMDeferred, LLMRequest, LLMResult

GEMMA_MODEL = "google/gemma-4-26b-a4b-it:free"
FREE_MODEL = "openrouter/free"


@dataclass(frozen=True)
class OpenRouterOptions:
    shared_database_url: str | None = None
    requests_per_minute: int = 5
    requests_per_day: int = 15
    cache_ttl_s: float = 3600
    cache_size: int = 256
    timeout_s: float = 45
    max_attempts: int = 2
    max_retry_wait_s: float = 2
    # Баланс провайдера в ₽ на старте журнала расхода (LLM_BUDGET_RUB); 0 — не задан, Grafana покажет только расход.
    budget_rub: float = 0

    def cost_rub(self, input_tokens: int, output_tokens: int) -> float:
        return 0.0  # бесплатные планы; платный провайдер переопределяет по своему прайсу

    def __post_init__(self) -> None:
        if not all(math.isfinite(v) for v in (self.timeout_s, self.cache_ttl_s, self.max_retry_wait_s)):
            raise ValueError("временные лимиты должны быть конечными")
        if min(self.requests_per_minute, self.requests_per_day, self.cache_size) < 0:
            raise ValueError("лимиты и размер кэша должны быть неотрицательны")
        if self.timeout_s <= 0 or not 1 <= self.max_attempts <= 3:
            raise ValueError("timeout > 0, число попыток от 1 до 3")
        if min(self.cache_ttl_s, self.max_retry_wait_s, self.budget_rub) < 0:
            raise ValueError("TTL, ожидание и бюджет должны быть неотрицательны")


def request_key(req: LLMRequest, model: str) -> str:
    # replay_key намеренно не используется: кэш должен учитывать схему и полный промпт.
    payload = [model, req.purpose, req.tier, req.system, req.user, req.schema, req.max_tokens]
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class Runtime:
    def __init__(self, options: OpenRouterOptions, clock: Clock, provider: str = "OpenRouter") -> None:
        self.options, self.clock, self.provider = options, clock, provider
        self.minute: deque[float] = deque()
        self.day: str = ""
        self.daily = 0
        self.blocked_until = 0.0
        self.cache: OrderedDict[str, tuple[float, LLMResult]] = OrderedDict()

    def reserve(self) -> None:
        now = self.clock.now().timestamp()
        day = self.clock.now().astimezone(UTC).date().isoformat()
        if day != self.day:
            self.day, self.daily = day, 0
        while self.minute and self.minute[0] <= now - 60:
            self.minute.popleft()
        if now < self.blocked_until:
            raise LLMDeferred(f"{self.provider}: Retry-After ещё не истёк", retry_after_s=self.blocked_until - now)
        if len(self.minute) >= self.options.requests_per_minute or self.daily >= self.options.requests_per_day:
            raise LLMDeferred(
                f"{self.provider}: локальный лимит запросов исчерпан",
                retry_after_s=86400 if self.daily >= self.options.requests_per_day else 60,
            )
        self.minute.append(now)
        self.daily += 1  # неудачные попытки и HTTP-retry тоже расходуют квоту

    def get(self, key: str) -> LLMResult | None:
        item = self.cache.get(key)
        if item is None:
            return None
        until, result = item
        if self.clock.now().timestamp() >= until:
            del self.cache[key]
            return None
        self.cache.move_to_end(key)
        return replace(deepcopy(result), input_tokens=0, output_tokens=0, meta={**result.meta, "cache_hit": True})

    def save(self, key: str, result: LLMResult) -> None:
        if not self.options.cache_size or not self.options.cache_ttl_s:
            return
        self.cache[key] = (self.clock.now().timestamp() + self.options.cache_ttl_s, deepcopy(result))
        self.cache.move_to_end(key)
        while len(self.cache) > self.options.cache_size:
            self.cache.popitem(last=False)


def retry_seconds(header: str | None, now: datetime, attempt: int) -> float:
    from email.utils import parsedate_to_datetime  # noqa: PLC0415

    if header:
        try:
            return max(0.0, float(header))
        except ValueError:
            try:
                return max(0.0, (parsedate_to_datetime(header) - now).total_seconds())
            except (ValueError, TypeError, OverflowError):
                pass
    return float(2**attempt)
