"""Groq Free Plan: два разрешённых GPT-OSS, общий контракт complete_json."""

import json
from contextlib import suppress
from dataclasses import replace
from typing import Any

import httpx

from odin_common.llm.chat import ChatCompletionsLLM
from odin_common.llm.groq_quota import GROQ_MODELS, GroqOptions, TokenQuota
from odin_common.llm.types import LLMRequest


def supports_strict(node: Any) -> bool:
    if isinstance(node, list):
        return all(supports_strict(value) for value in node)
    if not isinstance(node, dict):
        return True
    if "pattern" in node or "format" in node:
        return False
    if node.get("type") == "object":
        if node.get("additionalProperties") is not False:
            return False
        if set(node.get("properties", {})) != set(node.get("required", [])):
            return False
    return all(supports_strict(value) for value in node.values())


def gpt_oss_payload(body: dict[str, Any], req: LLMRequest, *, strict: bool = True) -> dict[str, Any]:
    """GPT-OSS у Groq и Cloud.ru: короткое рассуждение, без tool calls, JSON-режим там, где strict не годится."""
    if req.purpose in {"query_understanding", "hotelier_parse", "enrich_step"}:
        body["reasoning_effort"] = "low"
    if req.purpose == "enrich_step":
        body["tool_choice"] = "none"
        body["temperature"] = 0
        body["response_format"]["json_schema"]["name"] = "enrich_step"
        body["messages"][0]["content"] += (
            "\nНе вызывай инструменты через API провайдера. "
            "Верни только JSON-объект с описанием следующего действия. "
            "Python самостоятельно проверит и выполнит MCP-вызов."
        )
    if not (strict and supports_strict(req.schema)):
        body["response_format"] = {"type": "json_object"}
        body["messages"][0]["content"] += "\nВерни JSON по этой схеме (проверяется локально):\n" + json.dumps(
            req.schema, ensure_ascii=False, separators=(",", ":")
        )
    return body


class GroqLLM(ChatCompletionsLLM):
    provider = "groq"
    endpoint = "https://api.groq.com/openai/v1/chat/completions"
    model_error = "Groq: разрешены только GPT-OSS 120B/20B для выбранного Free Plan"
    default_options = GroqOptions()

    def model_allowed(self, model: str) -> bool:
        return model in GROQ_MODELS

    def payload(self, req: LLMRequest, model: str) -> dict[str, Any]:
        options = self.options if isinstance(self.options, GroqOptions) else GroqOptions()
        capped = replace(req, max_tokens=min(req.max_tokens, options.max_output_tokens))
        return gpt_oss_payload(super().payload(capped, model), req)

    def reserve(self, req: LLMRequest, model: str) -> None:
        if not hasattr(self, "token_quota"):
            options = self.options if isinstance(self.options, GroqOptions) else GroqOptions()
            self.token_quota = TokenQuota(options, self.runtime.clock)
        self.token_quota.reserve(self.payload(req, model), self.runtime.reserve)

    async def _send(self, req: LLMRequest, model: str) -> httpx.Response:
        response = await super()._send(req, model)
        if response.is_success:
            with suppress(ValueError):  # общий валидатор отклонит не-JSON
                self.token_quota.observe(response.json())
        return response
