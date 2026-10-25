"""Настройки воркера из окружения (общие — odin_common.settings.CommonSettings)."""

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


def find_dir(env_name: str, *candidates: str) -> Path:
    """Каталог из env, иначе первый существующий из кандидатов (от cwd и на уровень выше — для docker/локально)."""
    explicit = os.environ.get(env_name)
    options = [Path(explicit)] if explicit else []
    options += [Path(c) for c in candidates] + [Path("..") / c for c in candidates]
    return next((p for p in options if p.exists()), options[0])


@dataclass(frozen=True)
class AgentSettings:
    rephrase_questions: bool = field(default_factory=lambda: _env("HOTELIER_REPHRASE_QUESTIONS", "0") == "1")
    adaptive_collection: bool = field(default_factory=lambda: _env("AGENT_ADAPTIVE_COLLECTION", "1") == "1")
    enrichment_turns: int = field(default_factory=lambda: int(_env("AGENT_ENRICHMENT_TURNS", "3")))
    concurrency: int = field(default_factory=lambda: int(_env("WORKER_CONCURRENCY", "2")))
    mcp_concurrency: int = field(default_factory=lambda: int(_env("MCP_CONCURRENCY", "2")))
    refresh_batch_size: int = field(default_factory=lambda: int(_env("REFRESH_BATCH_SIZE", "100")))
    simulator: bool = field(default_factory=lambda: _env("HOTELIER_SIMULATOR", "0") == "1")
    max_attempts: int = field(default_factory=lambda: int(_env("JOB_MAX_ATTEMPTS", "5")))
    refresh_interval_s: float = field(default_factory=lambda: float(_env("REFRESH_INTERVAL_SECONDS", "3600")))
    lease_s: float = field(default_factory=lambda: float(_env("JOB_LEASE_SECONDS", "300")))
    job_timeout_s: float = field(default_factory=lambda: float(_env("JOB_TIMEOUT_SECONDS", "120")))
    poll_s: float = field(default_factory=lambda: float(_env("WORKER_POLL_SECONDS", "0.5")))
    health_port: int = field(default_factory=lambda: int(_env("HEALTH_PORT", "9101")))
    catalog_dir: Path = field(default_factory=lambda: find_dir("CATALOG_DIR", "catalog"))
    contracts_dir: Path = field(default_factory=lambda: find_dir("CONTRACTS_DIR", "contracts"))
    labels_path: Path = field(default_factory=lambda: find_dir("LABELS_DIR", "data/labels") / "labels.csv")

    def __post_init__(self) -> None:
        if min(self.concurrency, self.mcp_concurrency, self.refresh_batch_size) < 1:
            raise ValueError("конкурентность и размер пакета должны быть положительны")
        if self.job_timeout_s <= 0 or self.lease_s <= self.job_timeout_s:
            raise ValueError("JOB_LEASE_SECONDS должен быть больше положительного JOB_TIMEOUT_SECONDS")
