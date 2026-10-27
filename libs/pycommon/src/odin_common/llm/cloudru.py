"""Cloud.ru Foundation Models: GPT-OSS 120B на серверах Cloud.ru в РФ — доступен и с российских адресов."""

from dataclasses import dataclass
from typing import Any

from odin_common.llm.chat import ChatCompletionsLLM
from odin_common.llm.groq import gpt_oss_payload
from odin_common.llm.runtime import OpenRouterOptions
from odin_common.llm.types import LLMRequest

CLOUDRU_MODEL = "openai/gpt-oss-120b"


@dataclass(frozen=True)
class CloudRuOptions(OpenRouterOptions):
    # Платный провайдер: лимиты — предохранитель бюджета (~0,08 ₽ за вызов), а не квота бесплатного плана.
    requests_per_minute: int = 60
    requests_per_day: int = 3000

    def cost_rub(self, input_tokens: int, output_tokens: int) -> float:
        # Прайс gpt-oss-120b в Cloud.ru, ₽ за 1M токенов (с НДС), проверен 27.10.2026; счёт идёт по usage ответа.
        return (input_tokens * 15.86 + output_tokens * 61) / 1_000_000


class CloudRuLLM(ChatCompletionsLLM):
    provider = "cloudru"
    endpoint = "https://foundation-models.api.cloud.ru/v1/chat/completions"
    model_error = (
        "Cloud.ru: разрешена только gpt-oss-120b (хостится в РФ; «внешние» модели идут через зарубежных провайдеров)"
    )
    default_options = CloudRuOptions()

    def model_allowed(self, model: str) -> bool:
        return model == CLOUDRU_MODEL

    def payload(self, req: LLMRequest, model: str) -> dict[str, Any]:
        # strict-схема у Cloud.ru ломает выбор из длинного enum (QU кладёт всё в unmapped):
        # JSON-режим со схемой в промпте, ответ проверяется локально
        return gpt_oss_payload(super().payload(req, model), req, strict=False)
