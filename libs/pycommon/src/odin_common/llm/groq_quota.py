"""Консервативное резервирование токенов Groq до HTTP-вызова, на процесс."""

import json
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC
from typing import Any

from odin_common.clock import Clock
from odin_common.llm.runtime import OpenRouterOptions
from odin_common.llm.types import LLMDeferred, LLMUnavailable

GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_MODELS = frozenset({GROQ_MODEL, "openai/gpt-oss-20b"})


@dataclass(frozen=True)
class GroqOptions(OpenRouterOptions):
    requests_per_minute: int = 10
    requests_per_day: int = 300
    tokens_per_minute: int = 8000
    tokens_per_day: int = 60000
    max_output_tokens: int = 1500

    def __post_init__(self) -> None:
        super().__post_init__()
        if min(self.tokens_per_minute, self.tokens_per_day) < 0 or self.max_output_tokens < 1:
            raise ValueError("неотрицательные квоты токенов, max_output_tokens >= 1")


class TokenQuota:
    def __init__(self, options: GroqOptions, clock: Clock) -> None:
        self.options, self.clock = options, clock
        self.minute: deque[tuple[float, int]] = deque()
        self.day = ""
        self.daily = 0

    def reserve(self, payload: dict[str, Any], reserve_request: Callable[[], None]) -> None:
        now = self.clock.now()
        day = now.astimezone(UTC).date().isoformat()
        if day != self.day:
            self.day, self.daily = day, 0
        while self.minute and self.minute[0][0] <= now.timestamp() - 60:
            self.minute.popleft()
        # ponytail: UTF-8 bytes/4 + max output вместо токенизатора; оценка, не точный счёт.
        # Для строгого общего лимита нескольких реплик — tokenizer + Redis и provider headers.
        encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
        estimate = (len(encoded) + 3) // 4 + int(payload["max_tokens"])
        if estimate > min(self.options.tokens_per_minute, self.options.tokens_per_day):
            raise LLMUnavailable("groq: запрос превышает полный бюджет токенов")
        if estimate + sum(n for _, n in self.minute) > self.options.tokens_per_minute:
            raise LLMDeferred("groq: локальный лимит токенов в минуту исчерпан")
        if self.daily + estimate > self.options.tokens_per_day:
            raise LLMDeferred("groq: локальный дневной лимит токенов исчерпан")
        reserve_request()  # отказ по квоте запросов не должен резервировать токены
        self.minute.append((now.timestamp(), estimate))
        self.daily += estimate  # ошибки/retry не возвращают резерв, cache не резервирует

    def observe(self, body: Any) -> None:
        usage = body.get("usage") if isinstance(body, dict) else None
        if not isinstance(usage, dict) or not self.minute:
            return
        counts = [usage.get("prompt_tokens"), usage.get("completion_tokens")]
        if any(not isinstance(n, int) or isinstance(n, bool) or n < 0 for n in counts):
            return
        at, reserved = self.minute[-1]
        extra = max(0, sum(int(n) for n in counts if isinstance(n, int)) - reserved)
        self.minute[-1] = (at, reserved + extra)
        self.daily += extra
