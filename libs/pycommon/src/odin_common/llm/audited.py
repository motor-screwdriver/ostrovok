"""Аудит любого LLM (live, record, replay): строка llm_audit на вызов — кто, что спросил, что получил, почём.

В replay вызовы тоже пишутся (provider=replay, 0 ₽): видно, что делали пользователи, пока прод работает без ключа.
"""

import asyncio
import json
import time

from odin_common.audit import AuditLog
from odin_common.db.service_tables import llm_audit
from odin_common.llm.diagnostics import safe_error
from odin_common.llm.runtime import OpenRouterOptions
from odin_common.llm.types import LLMDeferred, LLMPort, LLMRefused, LLMRequest, LLMResult, LLMUnavailable, Tier


class AuditedLLM:
    def __init__(
        self, inner: LLMPort, dsn: str, *, provider: str, models: dict[Tier, str], options: OpenRouterOptions
    ) -> None:
        self.inner, self.provider, self.models, self.options = inner, provider, models, options
        self.audit = AuditLog(dsn, llm_audit)

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        started, result, status, error = time.perf_counter(), None, "error", None
        try:
            result = await self.inner.complete_json(req)
            status = _success(result)
            return result
        except BaseException as exc:  # отмену по таймауту поиска тоже видно в аудите
            status, error = self._failure(exc), safe_error(str(exc) or type(exc).__name__, 300)
            raise
        finally:
            self._record(req, result, status, error, time.perf_counter() - started)

    def _record(
        self, req: LLMRequest, result: LLMResult | None, status: str, error: str | None, elapsed: float
    ) -> None:
        paid = (result.input_tokens, result.output_tokens) if result and status == "ok" else (0, 0)
        self.audit.record(
            purpose=req.purpose,
            provider=self.provider,
            model=result.model if result else self.models.get(req.tier, "?"),
            status=status,
            error=error,
            input_tokens=paid[0],
            output_tokens=paid[1],
            rub=self.options.cost_rub(*paid),
            latency_ms=round(elapsed * 1000, 1),
            prompt=req.user,
            response=json.dumps(result.data, ensure_ascii=False) if result else None,
        )

    def _failure(self, exc: BaseException) -> str:
        if isinstance(exc, asyncio.CancelledError):
            return "cancelled"
        if isinstance(exc, LLMUnavailable) and self.provider == "replay":
            return "replay_miss"  # в кассете нет ответа — сработали правила
        for kind, name in ((LLMRefused, "refused"), (LLMDeferred, "deferred"), (LLMUnavailable, "unavailable")):
            if isinstance(exc, kind):
                return name
        return "error"


def _success(result: LLMResult) -> str:
    if result.from_cassette:
        return "replay"
    return "cache_hit" if result.meta.get("cache_hit") else "ok"
