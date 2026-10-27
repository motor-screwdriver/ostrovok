"""Выбор LLM фонового контура; глобальные настройки Search Agent не меняются."""

import os
from dataclasses import replace

from odin_common.llm.cloudru import CLOUDRU_MODEL
from odin_common.llm.gateway import build_llm
from odin_common.llm.gemini_options import GEMINI_MODEL
from odin_common.llm.groq_quota import GROQ_MODEL
from odin_common.llm.runtime import FREE_MODEL
from odin_common.llm.types import LLMPort
from odin_common.settings import CommonSettings


def collection_settings(common: CommonSettings) -> CommonSettings:
    provider = os.getenv("COLLECTION_LLM_PROVIDER", "gemini")
    default = {"gemini": GEMINI_MODEL, "groq": GROQ_MODEL, "openrouter": FREE_MODEL, "cloudru": CLOUDRU_MODEL}.get(
        provider, ""
    )
    return replace(
        common,
        llm_provider=provider,
        llm_mode=os.getenv("COLLECTION_LLM_MODE", common.llm_mode),
        llm_model_smart=os.getenv("COLLECTION_LLM_MODEL_SMART", default),
        llm_model_fast=os.getenv("COLLECTION_LLM_MODEL_FAST", default),
    )


def build_collection_llm(common: CommonSettings) -> LLMPort:
    s = collection_settings(common)
    # Резерв выбирается явно COLLECTION_LLM_PROVIDER=groq; автоматических переключений/циклов нет.
    return build_llm(
        s.llm_mode, s.llm_api_key, s.cassette_dir, s.models, provider=s.llm_provider, options=s.llm_options
    )
