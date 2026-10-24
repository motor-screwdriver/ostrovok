"""Адаптер прежнего провайдера Anthropic, сохранён для совместимости."""

import time

from odin_common.llm.types import (
    LLM_CALLS,
    LLM_LATENCY,
    LLM_TOKENS,
    LLMRequest,
    LLMResult,
    LLMUnavailable,
    Tier,
)
from odin_common.llm.validation import parse_json


class AnthropicLLM:
    def __init__(self, api_key: str, models: dict[Tier, str], timeout_s: float = 60.0) -> None:
        import anthropic  # noqa: PLC0415 — импорт только в live-режиме

        self._client = anthropic.AsyncAnthropic(api_key=api_key, timeout=timeout_s, max_retries=2)
        self._errors: tuple[type[Exception], ...] = (anthropic.APIError,)
        self.models = models

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        model = self.models[req.tier]
        started = time.perf_counter()
        try:
            resp = await self._client.messages.create(
                model=model,
                max_tokens=req.max_tokens,
                system=req.system,
                messages=[{"role": "user", "content": req.user}],
                output_config={"format": {"type": "json_schema", "schema": req.schema}},
            )
        except self._errors as exc:
            LLM_CALLS.labels(req.purpose, "live", "error").inc()
            raise LLMUnavailable(f"ошибка API: {type(exc).__name__}") from exc
        finally:
            LLM_LATENCY.labels(req.purpose).observe(time.perf_counter() - started)
        if resp.stop_reason in ("refusal", "max_tokens"):
            LLM_CALLS.labels(req.purpose, "live", resp.stop_reason).inc()
            raise LLMUnavailable(f"stop_reason={resp.stop_reason}")
        text = next((b.text for b in resp.content if b.type == "text"), None)
        if text is None:  # ответ без текстового блока (только tool_use/thinking) — как ошибка LLM, не StopIteration
            LLM_CALLS.labels(req.purpose, "live", "no_text").inc()
            raise LLMUnavailable("в ответе нет текстового блока")
        LLM_CALLS.labels(req.purpose, "live", "ok").inc()
        LLM_TOKENS.labels(req.purpose, "input").inc(resp.usage.input_tokens)
        LLM_TOKENS.labels(req.purpose, "output").inc(resp.usage.output_tokens)
        return LLMResult(
            data=parse_json(text, req.schema),
            model=model,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
        )
