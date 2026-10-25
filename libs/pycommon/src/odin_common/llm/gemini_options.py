"""Бюджет Gemini для общего Google-проекта, отдельно от legacy настроек поиска/Groq."""

import math
import os
from dataclasses import dataclass
from typing import Any

from odin_common.llm.runtime import OpenRouterOptions

GEMINI_MODEL = "gemini-3.5-flash-lite"


@dataclass(frozen=True)
class GeminiOptions(OpenRouterOptions):
    requests_per_minute: int = 10
    requests_per_day: int = 450
    input_tokens_per_minute: int = 200_000
    max_output_tokens: int = 4096
    max_attempts: int = 1
    min_retry_after_s: float = 60
    quota_scope: str = "hotelness"

    def __post_init__(self) -> None:
        super().__post_init__()
        if not 0 <= self.requests_per_minute <= 10 or not 0 <= self.requests_per_day <= 450:
            raise ValueError("Gemini: бюджет не выше 10 RPM / 450 RPD")
        if not 0 <= self.input_tokens_per_minute <= 200_000 or self.max_output_tokens < 1:
            raise ValueError("Gemini: input TPM не выше 200000, max_output_tokens >= 1")
        if (
            self.max_attempts != 1
            or not math.isfinite(self.min_retry_after_s)
            or self.min_retry_after_s < 60
            or not self.quota_scope.strip()
        ):
            raise ValueError("Gemini: одна HTTP-попытка, cooldown >= 60 с, непустой quota_scope")


def input_token_bound(payload: dict[str, Any]) -> int:
    import json  # noqa: PLC0415

    # ponytail: байты UTF-8 — завышенная оценка text input без SDK/токенизатора; output не включаем.
    return len(json.dumps({k: payload[k] for k in ("messages", "response_format")}, ensure_ascii=False).encode())


def gemini_options(database_url: str) -> GeminiOptions:
    return GeminiOptions(
        shared_database_url=database_url,  # Общая квота обязательна в production, независимо от LLM_SHARED_QUOTA.
        requests_per_minute=int(os.getenv("GEMINI_REQUESTS_PER_MINUTE", "10")),
        requests_per_day=int(os.getenv("GEMINI_REQUESTS_PER_DAY", "450")),
        input_tokens_per_minute=int(os.getenv("GEMINI_INPUT_TOKENS_PER_MINUTE", "200000")),
        max_output_tokens=int(os.getenv("GEMINI_MAX_OUTPUT_TOKENS", "4096")),
        timeout_s=float(os.getenv("GEMINI_TIMEOUT_SECONDS", "45")),
        quota_scope=os.getenv("GEMINI_QUOTA_SCOPE", "hotelness"),
    )
