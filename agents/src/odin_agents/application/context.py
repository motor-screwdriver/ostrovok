"""Зависимости обработчиков задач (собираются в bootstrap)."""

from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

from odin_common.clock import Clock
from odin_common.llm import LLMPort

from odin_agents.application.llm_call import Budget
from odin_agents.application.ports import HotelierChannel, McpPort, TruthPort, UnitOfWork
from odin_agents.application.toolcat import ToolCatalog
from odin_agents.domain.trust import Trust

_JOB_BUDGET: ContextVar[Budget | None] = ContextVar("job_budget", default=None)
PRIORITY_INTERACTIVE, PRIORITY_COLLECT, PRIORITY_REFRESH = 10, 100, 200


@dataclass
class Limits:
    max_steps: int = 8
    max_tokens: int = 20_000
    timeout_s: float = 60.0
    llm_attempts: int = 3

    def _new(self) -> Budget:
        return Budget(self.max_steps, self.max_tokens, self.timeout_s, self.llm_attempts)

    def begin_job(self) -> None:
        """Начало задачи: все LLM-вызовы внутри неё делят один бюджет токенов (а не по бюджету на вызов)."""
        _JOB_BUDGET.set(self._new())

    def budget(self) -> Budget:
        return _JOB_BUDGET.get() or self._new()


@dataclass
class Ctx:
    uow: UnitOfWork
    mcp: McpPort
    llm: LLMPort
    clock: Clock
    trust: Trust
    tools: ToolCatalog
    channel: HotelierChannel
    truth: TruthPort
    lexicon: list[dict[str, Any]] = field(default_factory=list)
    limits: Limits = field(default_factory=Limits)
    seed: int = 42
    rephrase_questions: bool = True
    adaptive_collection: bool = False
    enrichment_turns: int = 3
    refresh_batch_size: int = 100
