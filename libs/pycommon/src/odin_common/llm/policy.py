"""Временное отключение детерминированных LLM-фолбэков через окружение."""

import os

from odin_common.llm.types import LLMUnavailable


def fallback_enabled() -> bool:
    return os.getenv("LLM_FALLBACK_ENABLED", "1").strip().lower() not in {"0", "false", "no", "off"}


def require_fallback(reason: str) -> None:
    if not fallback_enabled():
        raise LLMUnavailable(f"LLM недоступна или ответ отклонён; фолбэк отключён: {reason}")
