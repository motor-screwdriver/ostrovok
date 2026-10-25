"""Gemini OpenAI-compatible: только response_format=json_schema, без text-only JSON режима."""

import math
from dataclasses import replace
from typing import Any

import httpx

from odin_common.llm.chat import ChatCompletionsLLM
from odin_common.llm.gemini_options import GEMINI_MODEL, GeminiOptions, input_token_bound
from odin_common.llm.runtime import retry_seconds
from odin_common.llm.types import LLMDeferred, LLMRequest, LLMUnavailable


class GeminiLLM(ChatCompletionsLLM):
    provider = "gemini"
    endpoint = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    model_error = f"Gemini: разрешена модель {GEMINI_MODEL}"
    default_options = GeminiOptions()

    def model_allowed(self, model: str) -> bool:
        return model == GEMINI_MODEL

    def payload(self, req: LLMRequest, model: str) -> dict[str, Any]:
        options = self.options if isinstance(self.options, GeminiOptions) else self.default_options
        return super().payload(replace(req, max_tokens=min(req.max_tokens, options.max_output_tokens)), model)

    def reserve(self, req: LLMRequest, model: str) -> None:
        if not isinstance(self.options, GeminiOptions):
            raise LLMUnavailable("gemini: требуется GeminiOptions с бюджетом input TPM")
        options = self.options
        if input_token_bound(self.payload(req, model)) > options.input_tokens_per_minute:
            raise LLMUnavailable("gemini: запрос не помещается в полный бюджет input TPM")
        super().reserve(req, model)

    async def _backoff(self, response: httpx.Response, attempt: int) -> None:
        options = self.options if isinstance(self.options, GeminiOptions) else self.default_options
        delay = retry_seconds(response.headers.get("Retry-After"), self.runtime.clock.now(), attempt)
        delay = max(options.min_retry_after_s, delay) if math.isfinite(delay) else 86400.0
        if self.shared:
            await self.shared.block(delay)
        self.runtime.blocked_until = max(self.runtime.blocked_until, self.runtime.clock.now().timestamp() + delay)
        raise LLMDeferred(f"gemini: HTTP {response.status_code}, повтор отложен", retry_after_s=delay)
