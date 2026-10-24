"""Composition root: собирает Ctx воркера из окружения и связывает application с infrastructure."""

from dataclasses import dataclass
from datetime import timedelta

from odin_common.clock import Clock, SystemClock
from odin_common.db.session import make_engine
from odin_common.llm import LLMPort, build_llm
from odin_common.settings import CommonSettings
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_agents.application.context import Ctx
from odin_agents.application.simulator import CabinetChannel, SimulatorChannel
from odin_agents.infrastructure.files import LabelTruth, load_lexicon, load_tools, load_trust
from odin_agents.infrastructure.mcp_client import McpHttpClient
from odin_agents.infrastructure.queue import JobQueue
from odin_agents.infrastructure.repo import make_uow
from odin_agents.settings import AgentSettings


@dataclass
class App:
    ctx: Ctx
    engine: AsyncEngine
    queue: JobQueue
    settings: AgentSettings
    common: CommonSettings


async def build_app(
    *,
    clock: Clock | None = None,
    llm: LLMPort | None = None,
    offset_days: float | None = None,
    worker_id: str = "worker",
) -> App:
    common, s = CommonSettings(), AgentSettings()
    if clock is None:
        offset = common.clock_offset if offset_days is None else timedelta(days=offset_days)
        clock = SystemClock(offset)
    engine = make_engine(common.database_url, pool_size=max(5, s.concurrency + 2))
    ctx = Ctx(
        uow=make_uow(engine, s.max_attempts),
        rephrase_questions=s.rephrase_questions,
        adaptive_collection=s.adaptive_collection,
        enrichment_turns=s.enrichment_turns,
        mcp=McpHttpClient(common.mcp_url),
        llm=llm
        or build_llm(
            common.llm_mode,
            common.llm_api_key,
            common.cassette_dir,
            common.models,
            provider=common.llm_provider,
            options=common.llm_options,
        ),
        clock=clock,
        trust=load_trust(s.catalog_dir),
        tools=load_tools(s.contracts_dir),
        channel=SimulatorChannel() if s.simulator else CabinetChannel(),
        truth=await LabelTruth.load(s.labels_path, engine) if s.simulator else LabelTruth(),
        lexicon=load_lexicon(s.catalog_dir),
    )
    queue = JobQueue(engine, f"{worker_id}-{id(ctx) % 10000}", s.lease_s)
    return App(ctx, engine, queue, s, common)
