"""Цикл одного LLM-вызова со строгой схемой: невалидный ответ → повтор с текстом ошибки → DeadLetter.
LLM недоступна → None (вызывающий берёт детерминированный фолбэк)."""

import time
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import TypeVar

import structlog
from odin_common.llm import LLMPort, LLMRequest, LLMUnavailable
from odin_common.llm.policy import require_fallback

from odin_agents.application.ports import DeadLetter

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


async def call_json(llm: LLMPort, req: LLMRequest, parse: Callable[[dict[str, object]], T], budget: Budget) -> T | None:
    """parse бросает ValueError с понятным текстом — он уходит в повторный запрос."""
    current = req
    for attempt in range(1, budget.llm_attempts + 1):
        try:
            res = await llm.complete_json(current)
        except LLMUnavailable as exc:
            require_fallback(str(exc))
            log.info("llm_fallback", purpose=req.purpose, reason=str(exc))
            return None
        budget.spend(res.input_tokens + res.output_tokens)
        try:
            return parse(res.data)
        except (ValueError, KeyError, TypeError) as exc:
            log.warning("llm_invalid", purpose=req.purpose, attempt=attempt, error=str(exc)[:300])
            current = replace(
                req,
                user=f"{req.user}\n\nПредыдущий ответ отклонён валидатором: {exc}. Исправь и ответь заново.",
                replay_key=None if req.replay_key is None else f"{req.replay_key}#retry{attempt}",
            )
    raise DeadLetter(f"LLM {budget.llm_attempts} раза вернула невалидный ответ ({req.purpose})")
