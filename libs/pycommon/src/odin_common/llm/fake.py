"""Фейк LLM для тестов: ответы по purpose, запись всех запросов."""

from collections.abc import Callable
from typing import Any

from odin_common.llm.gateway import LLMRequest, LLMResult, LLMUnavailable

Responder = dict[str, Any] | Callable[[LLMRequest], dict[str, Any]] | Exception


class FakeLLM:
    def __init__(self, responses: dict[str, Responder] | None = None) -> None:
        self.responses = responses or {}
        self.requests: list[LLMRequest] = []

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        self.requests.append(req)
        r = self.responses.get(req.purpose)
        if r is None:
            raise LLMUnavailable(f"FakeLLM: нет ответа для {req.purpose}")
        if isinstance(r, Exception):
            raise r
        data = r(req) if callable(r) else r
        return LLMResult(data=data, model="fake", input_tokens=10, output_tokens=10)
