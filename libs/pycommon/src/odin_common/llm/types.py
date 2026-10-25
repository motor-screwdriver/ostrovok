"""Общий интерфейс LLM и метрики; не зависит от провайдера."""

from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

from prometheus_client import Counter, Histogram

Tier = Literal["smart", "fast"]

LLM_CALLS = Counter("odin_llm_calls_total", "Вызовы LLM", ["purpose", "mode", "outcome"])
LLM_TOKENS = Counter("odin_llm_tokens_total", "Токены LLM", ["purpose", "direction"])
LLM_LATENCY = Histogram("odin_llm_latency_seconds", "Задержка LLM", ["purpose"])


class LLMUnavailable(Exception):
    """LLM недоступна (нет ключа, нет записи в кассете, ошибка API). Нужен фолбэк."""


class LLMRefused(LLMUnavailable):
    """Explicit provider safety refusal; never turn it into an authoring fallback."""


class LLMDeferred(LLMUnavailable):
    """Временный сбой или квота: worker повторяет с backoff, search использует фолбэк."""

    def __init__(self, message: str, *, retry_after_s: float | None = None) -> None:
        super().__init__(message)
        self.retry_after_s = retry_after_s


@dataclass(frozen=True)
class LLMRequest:
    purpose: str  # query_understanding | explanation | plan | extract | hotelier_parse | feature_author | ...
    tier: Tier
    system: str
    user: str
    schema: dict[str, Any]  # JSON Schema ответа (additionalProperties: false)
    replay_key: str | None = None  # нормализованный вход для кассеты; по умолчанию — весь запрос
    max_tokens: int = 4000


@dataclass(frozen=True)
class LLMResult:
    data: dict[str, Any]
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    from_cassette: bool = False
    meta: dict[str, Any] = field(default_factory=dict)


class LLMPort(Protocol):
    async def complete_json(self, req: LLMRequest) -> LLMResult: ...
