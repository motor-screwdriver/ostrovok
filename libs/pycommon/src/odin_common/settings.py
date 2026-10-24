"""Общие переменные окружения. Модули читают свои поверх этих."""

import os
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path

from odin_common.llm.gateway import Tier


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


@dataclass(frozen=True)
class CommonSettings:
    region: str = field(default_factory=lambda: _env("REGION", "barcelona"))
    database_url: str = field(
        default_factory=lambda: _env("DATABASE_URL", "postgresql+asyncpg://odin:odin@localhost:55432/odin")
    )
    redis_url: str = field(default_factory=lambda: _env("REDIS_URL", "redis://localhost:56379/0"))
    llm_mode: str = field(default_factory=lambda: _env("LLM_MODE", "replay"))
    anthropic_api_key: str | None = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY") or None)
    llm_model_smart: str = field(default_factory=lambda: _env("LLM_MODEL_SMART", "claude-opus-5-5"))
    llm_model_fast: str = field(default_factory=lambda: _env("LLM_MODEL_FAST", "claude-haiku-5-5"))
    cassette_dir: Path = field(default_factory=lambda: Path(_env("LLM_CASSETTE_DIR", "data/demo/llm_cassette")))
    catalog_dir: Path = field(default_factory=lambda: Path(_env("CATALOG_DIR", "catalog")))
    mcp_url: str = field(default_factory=lambda: _env("MCP_URL", "http://localhost:8100"))
    clock_offset_days: float = field(default_factory=lambda: float(_env("CLOCK_OFFSET_DAYS", "0")))
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO"))

    @property
    def models(self) -> dict[Tier, str]:
        return {"smart": self.llm_model_smart, "fast": self.llm_model_fast}

    @property
    def clock_offset(self) -> timedelta:
        return timedelta(days=self.clock_offset_days)
