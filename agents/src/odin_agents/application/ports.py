"""Порты application-слоя: репозиторий (одна транзакция), MCP-клиент, канал отельера, «правда» симулятора."""

from collections.abc import Callable
from contextlib import AbstractAsyncContextManager
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Protocol

from odin_common.catalog import FeatureSpec

from odin_agents.domain.fold import Folded, Obs, Scalar

RETRYABLE_TOOL_CODES = {"source_unavailable", "rate_limited", "timeout"}
# MCP отвечает source_unavailable и когда источник не настроен: повтор не поможет, итог — unknown сразу.
# Сюда же «LLM недоступна» (нет ключа / нет записи в кассете): text.extract ретраить бессмысленно
NOT_CONFIGURED_MARKERS = (
    "нет ключа",
    "не настроен",
    "не поддерж",
    "not configured",
    "not supported",
    "нет записи в кассете",
    "llm недоступна",
    "нет текстового блока",
)
# Источник надолго закрыл доступ (403 Forbidden / 410 Gone): повтор бессмыслен — идём к другому источнику
# или вопросу отельеру. Текст приходит из mcp http-клиента: «<source>: HTTP 403».
BLOCKED_SOURCE_MARKERS = ("http 403", "http 410")


class ToolError(Exception):
    """Ошибка MCP-инструмента: code из contracts/mcp-tools.yaml."""

    def __init__(self, code: str, message: str = "") -> None:
        super().__init__(f"{code}: {message}")
        self.code, self.message = code, message

    @property
    def category(self) -> str:
        text = self.message.lower()
        if "quota" in text or "429" in text:
            return "quota"
        if "http 403" in text:
            return "http_403"
        if "http 410" in text:
            return "http_410"
        return self.code

    @property
    def retryable(self) -> bool:
        lowered = self.message.lower()
        if any(m in lowered for m in NOT_CONFIGURED_MARKERS) or any(m in lowered for m in BLOCKED_SOURCE_MARKERS):
            return False
        return self.code in RETRYABLE_TOOL_CODES


class Retry(Exception):
    """Задачу стоит повторить позже (attempts+1, бэкофф).

    defer=True — ждём восстановления лимита LLM-провайдера: run_after = реальное время восстановления,
    попытки не расходуются."""

    def __init__(self, message: str, *, retry_after_s: float | None = None, defer: bool = False) -> None:
        super().__init__(message)
        self.retry_after_s = retry_after_s
        self.defer = defer


class DeadLetter(Exception):
    """Повтор не поможет — задача сразу в dead-letter."""


@dataclass(frozen=True)
class Job:
    id: int
    kind: str
    payload: dict[str, Any]
    key: str
    attempts: int = 0
    max_attempts: int = 5

    @property
    def last_attempt(self) -> bool:
        return self.attempts + 1 >= self.max_attempts


@dataclass(frozen=True)
class Unit:
    id: str
    hotel_id: str
    level: str
    label: str
    facade_side: str | None = None


@dataclass(frozen=True)
class NewObs:
    unit_id: str
    feature_code: str
    value: Scalar
    source: str
    source_version: str
    method: str
    confidence: float
    observed_at: datetime
    idempotency_key: str
    evidence: dict[str, Any] = field(default_factory=dict)
    details: dict[str, Any] = field(default_factory=dict)
    job_id: int | None = None


@dataclass(frozen=True)
class CurrentValue:
    value: Scalar
    details: dict[str, Any]
    status: str
    version: int
    confidence: float
    conflict: dict[str, Any] | None
    observation_ids: list[str]


class Repo(Protocol):
    """Все методы работают в одной транзакции (см. UnitOfWork)."""

    async def list_specs(self) -> list[FeatureSpec]: ...
    async def get_spec(self, code: str) -> FeatureSpec | None: ...
    async def get_plan(self, code: str, version: int) -> list[dict[str, Any]] | None: ...
    async def save_plan(self, code: str, version: int, plan: list[dict[str, Any]]) -> None: ...
    async def insert_feature(self, spec: FeatureSpec) -> bool: ...
    async def sync_feature(self, spec: FeatureSpec) -> bool: ...
    async def get_unit(self, unit_id: str) -> Unit | None: ...
    async def hotel_units(self, hotel_id: str) -> list[Unit]: ...
    async def unit_ids(self, level: str, limit: int | None = 20) -> list[str]: ...
    async def add_room_units(self, hotel_id: str, facade_side: str | None, rooms: list[str]) -> int: ...
    async def insert_observation(self, obs: NewObs) -> bool: ...
    async def observations(self, unit_id: str, code: str) -> list[Obs]: ...
    async def record_verification(self, observation_id: str, proof: dict[str, Any]) -> None: ...
    async def last_observation_at(self, unit_id: str, code: str) -> str: ...
    async def get_value(self, unit_id: str, code: str) -> CurrentValue | None: ...
    async def save_value(self, unit_id: str, code: str, folded: Folded, version: int, history: bool) -> None: ...
    async def mark_stale(self, now: datetime) -> list[tuple[str, str]]:
        """Просрочить значения (+история) и вернуть ВСЕ устаревшие (юнит, признак)."""
        ...

    async def value_pairs(self) -> list[tuple[str, str]]:
        """Все (юнит, признак) из feature_values."""
        ...

    async def due_unknown(self, now: datetime) -> list[tuple[str, str]]: ...
    async def outdated_by_source(self) -> list[tuple[str, str, str]]: ...
    async def enqueue(self, kind: str, payload: dict[str, Any], key: str, priority: int = 100) -> bool: ...
    async def has_open_question(self, hotel_id: str, code: str, unit_id: str | None) -> bool: ...
    async def close_conflict_questions(self, unit_id: str, code: str) -> int: ...
    async def insert_question(self, row: dict[str, Any]) -> str: ...
    async def get_question(self, question_id: str, *, lock: bool = False) -> dict[str, Any] | None: ...
    async def update_question(self, question_id: str, **fields: Any) -> None: ...
    async def hotel_name(self, hotel_id: str) -> str | None: ...


UnitOfWork = Callable[[], AbstractAsyncContextManager[Repo]]


class McpPort(Protocol):
    async def call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        """Полное имя «server.tool» → envelope {result, source, source_version, method, evidence}.
        Ошибка инструмента или транспорта → ToolError."""
        ...


class HotelierChannel(Protocol):
    async def deliver(self, repo: Repo, question_id: str) -> None: ...


class TruthPort(Protocol):
    def truth(self, hotel_id: str, unit: str, feature_code: str) -> tuple[bool, Scalar]:
        """(есть ли строка разметки, значение). unit — «hotel» или сторона фасада «W»."""
        ...
