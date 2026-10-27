"""Общие переменные окружения. Модули читают свои поверх этих."""

import os
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path

from odin_common.llm.cloudru import CLOUDRU_MODEL, CloudRuOptions
from odin_common.llm.gateway import Tier
from odin_common.llm.gemini_options import GEMINI_MODEL, gemini_options
from odin_common.llm.groq_quota import GROQ_MODEL, GroqOptions
from odin_common.llm.runtime import FREE_MODEL, OpenRouterOptions


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


@dataclass(frozen=True)
class CommonSettings:
    region: str = field(default_factory=lambda: _env("REGION", "barcelona"))
    database_url: str = field(
        default_factory=lambda: _env("DATABASE_URL", "postgresql+asyncpg://odin:odin@localhost:55432/odin")
    )
    redis_url: str = field(default_factory=lambda: _env("REDIS_URL", "redis://localhost:56379/0"))
    search_mode: str = field(default_factory=lambda: _env("SEARCH_MODE", "hybrid"))
    search_llm_enabled: bool = field(default_factory=lambda: _env("SEARCH_LLM_ENABLED", "1") == "1")
    search_llm_timeout_s: float = field(default_factory=lambda: float(_env("SEARCH_LLM_TIMEOUT_SECONDS", "2")))
    explanation_mode: str = field(default_factory=lambda: _env("EXPLANATION_MODE", "facts"))
    llm_mode: str = field(default_factory=lambda: _env("LLM_MODE", "replay"))
    llm_provider: str = field(default_factory=lambda: _env("LLM_PROVIDER", "openrouter"))
    gemini_api_key: str | None = field(default_factory=lambda: os.environ.get("GEMINI_API_KEY") or None, repr=False)
    groq_api_key: str | None = field(default_factory=lambda: os.environ.get("GROQ_API_KEY") or None)
    openrouter_api_key: str | None = field(default_factory=lambda: os.environ.get("OPENROUTER_API_KEY") or None)
    cloudru_api_key: str | None = field(default_factory=lambda: os.environ.get("CLOUDRU_API_KEY") or None, repr=False)
    anthropic_api_key: str | None = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY") or None)
    llm_model_smart: str = field(default_factory=lambda: _env("LLM_MODEL_SMART", ""))
    llm_model_fast: str = field(default_factory=lambda: _env("LLM_MODEL_FAST", ""))
    cassette_dir: Path = field(default_factory=lambda: Path(_env("LLM_CASSETTE_DIR", "data/demo/llm_cassette")))
    catalog_dir: Path = field(default_factory=lambda: Path(_env("CATALOG_DIR", "catalog")))
    mcp_url: str = field(default_factory=lambda: _env("MCP_URL", "http://localhost:8100"))
    clock_offset_days: float = field(default_factory=lambda: float(_env("CLOCK_OFFSET_DAYS", "0")))
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO"))

    @property
    def models(self) -> dict[Tier, str]:
        default = {"gemini": GEMINI_MODEL, "groq": GROQ_MODEL, "cloudru": CLOUDRU_MODEL}.get(
            self.llm_provider, FREE_MODEL
        )
        return {"smart": self.llm_model_smart or default, "fast": self.llm_model_fast or default}

    @property
    def llm_api_key(self) -> str | None:
        keys = {
            "gemini": self.gemini_api_key,
            "groq": self.groq_api_key,
            "openrouter": self.openrouter_api_key,
            "cloudru": self.cloudru_api_key,
            "anthropic": self.anthropic_api_key,
        }
        if self.llm_provider not in keys:
            raise ValueError("неизвестный LLM_PROVIDER")
        return keys[self.llm_provider]

    @property
    def effective_llm_mode(self) -> str:
        return self.llm_mode if self.llm_api_key else "replay"

    @property
    def llm_options(self) -> OpenRouterOptions:
        if self.llm_provider == "gemini":
            return gemini_options(self.database_url)
        defaults = {"groq": GroqOptions(), "cloudru": CloudRuOptions()}.get(self.llm_provider, OpenRouterOptions())
        options = OpenRouterOptions(
            shared_database_url=self.database_url if _env("LLM_SHARED_QUOTA", "1") == "1" else None,
            requests_per_minute=int(_env("LLM_REQUESTS_PER_MINUTE", str(defaults.requests_per_minute))),
            requests_per_day=int(_env("LLM_REQUESTS_PER_DAY", str(defaults.requests_per_day))),
            cache_ttl_s=float(_env("LLM_CACHE_TTL_SECONDS", "3600")),
            cache_size=int(_env("LLM_CACHE_MAX_ENTRIES", "256")),
            timeout_s=float(_env("LLM_TIMEOUT_SECONDS", "45")),
            max_attempts=int(_env("LLM_MAX_ATTEMPTS", "2")),
            max_retry_wait_s=float(_env("LLM_MAX_RETRY_WAIT_SECONDS", "2")),
            budget_rub=float(_env("LLM_BUDGET_RUB", "0")),
        )

        if self.llm_provider == "groq":
            return GroqOptions(
                **vars(options),
                tokens_per_minute=int(_env("LLM_TOKENS_PER_MINUTE", "8000")),
                tokens_per_day=int(_env("LLM_TOKENS_PER_DAY", "60000")),
                max_output_tokens=int(_env("LLM_MAX_OUTPUT_TOKENS", "1500")),
            )
        if self.llm_provider == "cloudru":
            return CloudRuOptions(**vars(options))
        return options

    @property
    def clock_offset(self) -> timedelta:
        return timedelta(days=self.clock_offset_days)
