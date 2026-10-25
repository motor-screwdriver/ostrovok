"""Цикл одного LLM-вызова со строгой схемой: невалидный ответ → повтор с текстом ошибки → DeadLetter.
LLM недоступна → None (вызывающий берёт детерминированный фолбэк)."""

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import TypeVar

import structlog
from odin_common.llm import LLMPort, LLMRequest, LLMUnavailable
from odin_common.llm.diagnostics import validation_diagnostic
from odin_common.llm.policy import require_fallback
from odin_common.llm.types import LLMDeferred, LLMRefused

from odin_agents.application.ports import DeadLetter, Retry

T = TypeVar("T")
log = structlog.get_logger()


@dataclass
class Budget:
    """Лимиты на задачу: шаги плана, токены LLM, время."""

    max_steps: int = 8
    max_tokens: int = 20_000
    timeout_s: float = 60.0
    llm_attempts: int = 3
    tokens: int = 0
    started: float = field(default_factory=time.monotonic)

    def spend(self, tokens: int) -> None:
        self.tokens += tokens
        if self.tokens > self.max_tokens:
            raise DeadLetter(f"бюджет токенов исчерпан: {self.tokens} > {self.max_tokens}")

    def remaining_s(self) -> float:
        return max(0.0, self.timeout_s - (time.monotonic() - self.started))


async def call_json(
    llm: LLMPort,
    req: LLMRequest,
    parse: Callable[[dict[str, object]], T],
    budget: Budget,
    *,
    attempts: int | None = None,
) -> T | None:
    """parse бросает ValueError с понятным текстом — он уходит в повторный запрос."""
    current = req
    ceiling = min(budget.llm_attempts, attempts or budget.llm_attempts)
    last_error = ""
    for attempt in range(1, ceiling + 1):
        try:
            res = await llm.complete_json(current)
        except LLMRefused:
            raise
        except LLMDeferred as exc:
            # Исчерпание квоты провайдера — не сбой задачи: ждём восстановления, attempts не тратим.
            raise Retry(str(exc), retry_after_s=exc.retry_after_s, defer=True) from exc
        except LLMUnavailable as exc:
            require_fallback(str(exc))
            log.info("llm_fallback", purpose=req.purpose, **validation_diagnostic(exc))
            return None
        budget.spend(res.input_tokens + res.output_tokens)
        try:
            return parse(res.data)
        except (ValueError, KeyError, TypeError) as exc:
            last_error = json.dumps(validation_diagnostic(exc), ensure_ascii=False)[:1200]
            log.warning("llm_invalid", purpose=req.purpose, attempt=attempt, **validation_diagnostic(exc))
            current = _correction(req, last_error, attempt)

    raise DeadLetter(f"LLM: невалидный ответ ({req.purpose}) после {ceiling} попыток: {last_error}")


def _correction(req: LLMRequest, error: str, attempt: int) -> LLMRequest:
    return replace(
        req,
        user=f"{req.user}\n\nПредыдущий ответ отклонён валидатором: {error}. "
        "Используй схемы выходов инструментов из реестра. Исправь и ответь заново.",
        replay_key=None if req.replay_key is None else f"{req.replay_key}#retry{attempt}",
    )
