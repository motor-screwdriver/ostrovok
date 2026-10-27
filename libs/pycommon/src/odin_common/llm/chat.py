"""Общий HTTP-путь OpenAI-compatible провайдеров с кэшем и локальной валидацией."""

import asyncio
import math
import time
from collections.abc import Awaitable, Callable
from typing import Any

import httpx
import structlog

from odin_common.audit import AuditLog
from odin_common.clock import Clock, SystemClock
from odin_common.db.service_tables import llm_audit
from odin_common.llm.diagnostics import safe_error
from odin_common.llm.runtime import OpenRouterOptions, Runtime, request_key, retry_seconds
from odin_common.llm.shared_quota import SharedQuota
from odin_common.llm.types import (
    LLM_CALLS,
    LLM_LATENCY,
    LLM_TOKENS,
    LLMDeferred,
    LLMRefused,
    LLMRequest,
    LLMResult,
    LLMUnavailable,
    Tier,
)
from odin_common.llm.validation import parse_json, validate_data


def tokens(value: Any) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("неверный счётчик токенов")
    return value


def completion(body: Any, req: LLMRequest, model: str, provider: str) -> LLMResult:
    try:
        if body.get("error"):
            raise ValueError("provider error")
        choice = body["choices"][0]
        message = choice["message"]
        if message.get("refusal") or choice["finish_reason"] == "content_filter":
            raise LLMRefused(f"{provider}: запрос отклонён политикой провайдера")
        if choice["finish_reason"] != "stop":
            raise ValueError("incomplete or refused")
        data = parse_json(message["content"], req.schema)
        usage = body.get("usage") or {}
        return LLMResult(
            data,
            body.get("model", model) if model == "openrouter/free" else model,
            tokens(usage.get("prompt_tokens", 0)),
            tokens(usage.get("completion_tokens", 0)),
            meta={"provider": provider},
        )
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError) as exc:
        raise LLMUnavailable(f"{provider}: некорректный или незавершённый ответ") from exc


class ChatCompletionsLLM:
    provider = "compatible"
    endpoint = ""
    model_error = "недопустимая модель"
    default_options = OpenRouterOptions()

    def model_allowed(self, model: str) -> bool:
        return False

    def __init__(  # noqa: PLR0913 — transport/clock/sleep позволяют тестировать без сети и ожидания
        self,
        api_key: str,
        models: dict[Tier, str],
        *,
        options: OpenRouterOptions | None = None,
        clock: Clock | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        if not models or any(not self.model_allowed(m) for m in models.values()):
            raise ValueError(self.model_error)
        self.api_key, self.models = api_key, dict(models)
        self.options = options or self.default_options
        self.runtime = Runtime(self.options, clock or SystemClock(), self.provider)
        self.transport, self.sleep = transport, sleep
        self.lock = asyncio.Lock()
        self.shared = (
            SharedQuota(self.options.shared_database_url, self.provider, api_key, self.options, self.runtime.clock)
            if self.options.shared_database_url
            else None
        )
        self.audit = AuditLog(self.options.shared_database_url, llm_audit) if self.options.shared_database_url else None

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        model, started = self.models[req.tier], time.perf_counter()
        result, status, error = None, "error", None
        try:
            result, status = await self._complete(req, model)
            return result
        except BaseException as exc:  # отмену по таймауту поиска тоже видно в аудите
            status, error = _outcome(exc), safe_error(str(exc) or type(exc).__name__, 300)
            raise
        finally:
            fresh = result if status == "ok" else None
            self._audit(req, model, status=status, error=error, fresh=fresh, started=started)

    def _audit(  # noqa: PLR0913 — одна строка аудита: исход вызова целиком
        self, req: LLMRequest, model: str, *, status: str, error: str | None, fresh: LLMResult | None, started: float
    ) -> None:
        if not self.audit:
            return
        used = (fresh.input_tokens, fresh.output_tokens) if fresh else (0, 0)
        self.audit.record(
            purpose=req.purpose,
            provider=self.provider,
            model=model,
            status=status,
            error=error,
            input_tokens=used[0],
            output_tokens=used[1],
            rub=self.options.cost_rub(*used),
            latency_ms=round((time.perf_counter() - started) * 1000, 1),
            prompt=req.user,
        )

    async def _complete(self, req: LLMRequest, model: str) -> tuple[LLMResult, str]:
        # ponytail: один запрос в полёте на процесс; для большого потока — shared Redis quota/cache.
        async with self.lock:
            key = request_key(req, model)
            if cached := self.runtime.get(key):
                validate_data(cached.data, req.schema)
                LLM_CALLS.labels(req.purpose, self.provider, "cache_hit").inc()
                return cached, "cache_hit"
            try:
                with LLM_LATENCY.labels(req.purpose).time():
                    result = await self._fetch(req, model)
            except LLMUnavailable:
                LLM_CALLS.labels(req.purpose, self.provider, "unavailable").inc()
                raise
            self.runtime.save(key, result)
            LLM_CALLS.labels(req.purpose, self.provider, "ok").inc()
            LLM_TOKENS.labels(req.purpose, "input").inc(result.input_tokens)
            LLM_TOKENS.labels(req.purpose, "output").inc(result.output_tokens)
            return result, "ok"

    async def _fetch(self, req: LLMRequest, model: str) -> LLMResult:
        for attempt in range(self.options.max_attempts):
            self.reserve(req, model)
            if self.shared:
                await self.shared.reserve(self.payload(req, model))
            response = await self._send(req, model)
            if response.status_code == 429 or response.status_code >= 500:
                await self._backoff(response, attempt)
                continue
            if response.is_error:
                _http_diagnostic(response, self.provider, req.purpose)
                raise LLMUnavailable(f"{self.provider}: HTTP {response.status_code}")
            try:
                return completion(response.json(), req, model, self.provider)
            except ValueError as exc:
                raise LLMUnavailable(f"{self.provider}: HTTP-ответ не JSON") from exc
        raise LLMUnavailable(f"{self.provider}: попытки исчерпаны")

    def payload(self, req: LLMRequest, model: str) -> dict[str, Any]:
        return {
            "model": model,
            "stream": False,
            "max_tokens": req.max_tokens,
            "messages": [{"role": "system", "content": req.system}, {"role": "user", "content": req.user}],
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "odin_response",
                    "strict": True,
                    "schema": req.schema,
                },
            },
        }

    def reserve(self, req: LLMRequest, model: str) -> None:
        self.runtime.reserve()

    async def _send(self, req: LLMRequest, model: str) -> httpx.Response:
        try:
            async with httpx.AsyncClient(timeout=self.options.timeout_s, transport=self.transport) as client:
                return await client.post(
                    self.endpoint,
                    json=self.payload(req, model),
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
        except httpx.RequestError as exc:
            raise LLMDeferred(f"{self.provider}: сеть недоступна или таймаут") from exc

    async def _backoff(self, response: httpx.Response, attempt: int) -> None:
        if response.status_code == 429 and "free-models-per-day" in response.text:
            raise LLMUnavailable("OpenRouter: исчерпан дневной лимит бесплатных моделей")
        now = self.runtime.clock.now()
        delay = retry_seconds(response.headers.get("Retry-After"), now, attempt)
        if not math.isfinite(delay):
            delay = 86400.0
        if self.shared:
            await self.shared.block(delay)
        self.runtime.blocked_until = max(self.runtime.blocked_until, now.timestamp() + delay)
        if attempt + 1 >= self.options.max_attempts or delay > self.options.max_retry_wait_s:
            raise LLMDeferred(f"{self.provider}: HTTP {response.status_code}, повтор отложен")
        await self.sleep(delay)


def _outcome(exc: BaseException) -> str:
    for kind, name in ((asyncio.CancelledError, "cancelled"), (LLMRefused, "refused"), (LLMDeferred, "deferred")):
        if isinstance(exc, kind):
            return name
    return "unavailable" if isinstance(exc, LLMUnavailable) else "error"


def _http_diagnostic(response: httpx.Response, provider: str, purpose: str) -> None:
    try:
        error = response.json().get("error", {})
        fields = {
            k: safe_error(str(error[k]), 300) for k in ("code", "status", "type", "param", "message") if k in error
        }
    except (ValueError, TypeError, AttributeError):
        fields = {}
    structlog.get_logger().warning(
        "llm_http_error", provider=provider, purpose=purpose, http_status=response.status_code, error=fields
    )
