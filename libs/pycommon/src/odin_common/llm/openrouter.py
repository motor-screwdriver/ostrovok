"""Бесплатные модели OpenRouter поверх общего OpenAI-compatible HTTP-пути."""

import json
from typing import Any

from odin_common.llm.chat import ChatCompletionsLLM
from odin_common.llm.runtime import GEMMA_MODEL
from odin_common.llm.types import LLMRequest


class OpenRouterLLM(ChatCompletionsLLM):
    provider = "openrouter"
    endpoint = "https://openrouter.ai/api/v1/chat/completions"
    model_error = "OpenRouter: разрешены openrouter/free или явные ID моделей с суффиксом :free"

    def model_allowed(self, model: str) -> bool:
        return model == "openrouter/free" or (model.endswith(":free") and model.count(":") == 1)

    def payload(self, req: LLMRequest, model: str) -> dict[str, Any]:
        body = super().payload(req, model)
        if model == GEMMA_MODEL:  # JSON mode, без schema enforcement у провайдера.
            body["response_format"] = {"type": "json_object"}
            body["messages"][0]["content"] += "\nВерни JSON по этой схеме (проверяется локально):\n" + json.dumps(
                req.schema, ensure_ascii=False, separators=(",", ":")
            )
            body["reasoning"] = {"enabled": False}
        body["provider"] = {"require_parameters": True, "max_price": {"prompt": 0, "completion": 0}}
        return body
