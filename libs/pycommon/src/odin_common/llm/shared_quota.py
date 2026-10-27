"""Общая квота реплик в существующем source_cache; отказ БД закрывает доступ к провайдеру."""

import hashlib
import json
from collections.abc import Callable
from datetime import timedelta
from typing import Any

import structlog
from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from odin_common.clock import Clock
from odin_common.db.service_tables import source_cache
from odin_common.llm.gemini_options import GeminiOptions, input_token_bound
from odin_common.llm.groq_quota import GroqOptions
from odin_common.llm.runtime import OpenRouterOptions
from odin_common.llm.types import LLMDeferred, LLMResult, LLMUnavailable


class SharedQuota:
    def __init__(self, dsn: str, provider: str, api_key: str, options: OpenRouterOptions, clock: Clock) -> None:
        self.engine = create_async_engine(dsn, poolclass=NullPool)
        scope = options.quota_scope if isinstance(options, GeminiOptions) else api_key
        self.key = hashlib.sha256(f"{provider}:{scope}".encode()).hexdigest()
        self.options, self.clock, self.provider = options, clock, provider

    async def reserve(self, payload: dict[str, Any]) -> None:
        # ponytail: UTF-8 bytes — верхняя оценка входа для byte-BPE; при росте нагрузки подключить токенизатор.
        count = (
            input_token_bound(payload)
            if isinstance(self.options, GeminiOptions)
            else len(json.dumps(payload, ensure_ascii=False).encode()) + int(payload["max_tokens"])
        )
        if isinstance(self.options, GroqOptions) and count > min(
            self.options.tokens_per_minute, self.options.tokens_per_day
        ):
            raise LLMUnavailable("groq: промпт не помещается в общий бюджет токенов, нужен короткий запрос или фолбэк")
        if isinstance(self.options, GeminiOptions) and count > self.options.input_tokens_per_minute:
            raise LLMUnavailable("gemini: запрос не помещается в полный бюджет input TPM")
        await self._change(count, 0)

    async def block(self, seconds: float) -> None:
        await self._change(None, seconds)

    async def spend(self, result: LLMResult) -> None:
        """Журнал расхода по usage ответа: из него Grafana считает остаток ₽ и суточного лимита."""
        try:
            await self._update("llm_spend", lambda state: spend_state(state, self.options, self.provider, result))
        except LLMDeferred:
            structlog.get_logger().warning("llm_spend_not_recorded", provider=self.provider)  # ответ уже получен

    async def _change(self, tokens: int | None, cooldown: float) -> None:
        def change(state: dict[str, Any]) -> dict[str, Any]:  # время — после взятия lock, как и раньше
            return reserve_state(state, self.options, self.clock.now().timestamp(), tokens, cooldown)

        await self._update("llm_quota", change)

    async def _update(self, source: str, change: Callable[[dict[str, Any]], dict[str, Any]]) -> None:
        try:
            async with self.engine.begin() as conn:
                await conn.execute(
                    text("SELECT pg_advisory_xact_lock(hashtextextended(:k, 0))"), {"k": f"{source}:{self.key}"}
                )
                now = self.clock.now()
                where = (source_cache.c.source == source, source_cache.c.key == self.key)
                updated = change((await conn.execute(select(source_cache.c.response).where(*where))).scalar() or {})
                values = {"response": updated, "fetched_at": now, "expires_at": now + timedelta(days=30)}
                stmt = insert(source_cache).values(source=source, key=self.key, **values)
                await conn.execute(stmt.on_conflict_do_update(index_elements=["source", "key"], set_=values))
        except (SQLAlchemyError, OSError) as exc:
            raise LLMDeferred("общая квота LLM недоступна") from exc


def spend_state(state: dict[str, Any], options: OpenRouterOptions, provider: str, result: LLMResult) -> dict[str, Any]:
    return {
        "provider": provider,
        "calls": state.get("calls", 0) + 1,
        "input_tokens": state.get("input_tokens", 0) + result.input_tokens,
        "output_tokens": state.get("output_tokens", 0) + result.output_tokens,
        "rub": state.get("rub", 0) + options.cost_rub(result.input_tokens, result.output_tokens),
        "budget_rub": options.budget_rub,
        "requests_per_day": options.requests_per_day,
    }


def reserve_state(
    state: dict[str, Any],
    options: OpenRouterOptions,
    now: float,
    tokens: int | None,
    cooldown: float = 0,
) -> dict[str, Any]:
    minute = [pair for pair in state.get("minute", []) if pair[0] > now - 60]
    # Скользящие 24 часа строже календарного лимита, в том числе при рассинхронизации часов реплик.
    day = [pair for pair in state.get("day", []) if pair[0] > now - 86400]
    blocked = max(state.get("blocked_until", 0), now + cooldown if cooldown else 0)
    if tokens is not None:
        if now < blocked or len(minute) >= options.requests_per_minute or len(day) >= options.requests_per_day:
            waits = [max(1.0, blocked - now)]
            if len(minute) >= options.requests_per_minute:
                waits.append(min(at for at, _ in minute) + 60 - now if minute else 60)
            if len(day) >= options.requests_per_day:
                waits.append(min(at for at, _ in day) + 86400 - now if day else 86400)
            raise LLMDeferred("общий лимит запросов LLM исчерпан или действует Retry-After", retry_after_s=max(waits))
        if isinstance(options, GeminiOptions) and sum(n for _, n in minute) + tokens > options.input_tokens_per_minute:
            wait = token_wait(minute, now, tokens, options.input_tokens_per_minute)
            raise LLMDeferred("gemini: общий лимит input TPM исчерпан", retry_after_s=wait)
        if isinstance(options, GroqOptions) and (
            sum(n for _, n in minute) + tokens > options.tokens_per_minute
            or sum(n for _, n in day) + tokens > options.tokens_per_day
        ):
            raise LLMDeferred("общий лимит токенов Groq исчерпан")
        minute = [*minute, [now, tokens]]
        day = [*day, [now, tokens]]
    return {"minute": minute, "day": day, "blocked_until": blocked}


def token_wait(minute: list[list[float]], now: float, tokens: int, limit: int) -> float:
    total = sum(n for _, n in minute) + tokens
    for at, count in sorted(minute):
        total -= count
        if total <= limit:
            return max(1.0, at + 60 - now)
    return 60.0
