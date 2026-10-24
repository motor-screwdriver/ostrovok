"""Фейки для тестов: MCP-клиент, спецификации из реального каталога, сборка Ctx."""

from pathlib import Path
from typing import Any

from odin_common.catalog import FeatureSpec
from odin_common.clock import FixedClock
from odin_common.llm.fake import FakeLLM

from odin_agents.application.context import Ctx
from odin_agents.application.ports import ToolError
from odin_agents.application.simulator import CabinetChannel, SimulatorChannel
from odin_agents.infrastructure.files import LabelTruth, load_lexicon, load_specs, load_tools, load_trust
from odin_agents.infrastructure.repo import make_uow

ROOT = Path(__file__).resolve().parents[2]
CATALOG, CONTRACTS = ROOT / "catalog", ROOT / "contracts"


def env(
    result: dict[str, Any], source: str = "osm", method: str = "geo_compute", version: str = "v1"
) -> dict[str, Any]:
    return {"result": result, "source": source, "source_version": version, "method": method, "evidence": {"n": 1}}


class FakeMcp:
    """tool → ответ | ToolError | список ответов по очереди; все вызовы пишутся в calls."""

    def __init__(self, answers: dict[str, Any] | None = None) -> None:
        self.answers: dict[str, Any] = answers or {}
        self.calls: list[tuple[str, dict[str, Any]]] = []

    async def call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        self.calls.append((tool, args))
        ans = self.answers.get(tool)
        if isinstance(ans, list):
            ans = ans.pop(0) if len(ans) > 1 else ans[0]
        if ans is None:
            raise ToolError("not_found", tool)
        if isinstance(ans, Exception):
            raise ans
        return dict(ans)


def make_ctx(
    engine: Any,
    mcp: FakeMcp,
    clock: FixedClock,
    llm: FakeLLM | None = None,
    *,
    simulator: bool = False,
    truth: LabelTruth | None = None,
    max_attempts: int = 5,
) -> Ctx:
    return Ctx(
        uow=make_uow(engine, max_attempts),
        mcp=mcp,
        llm=llm or FakeLLM(),
        clock=clock,
        trust=load_trust(CATALOG),
        tools=load_tools(CONTRACTS),
        channel=SimulatorChannel() if simulator else CabinetChannel(),
        truth=truth or LabelTruth(),
        lexicon=load_lexicon(CATALOG),
    )


def spec_of(code: str) -> FeatureSpec:
    return next(s for s in load_specs(CATALOG) if s.code == code)
