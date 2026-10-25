"""Два контура в одной изолированной PostgreSQL БД; HTTP in-process, MCP/LLM — фейки.

PYTHONPATH=agents/src:backend/src:backend/tests uv run --directory backend pytest ../tests/e2e/local_two_circuits.py
Пути PYTHONPATH должны быть абсолютными, если используется --directory.
"""

import pytest
import pytest_asyncio
from odin_agents.application.context import Ctx
from odin_agents.application.dispatch import run_job
from odin_agents.application.simulator import CabinetChannel
from odin_agents.infrastructure.files import (
    LabelTruth,
    load_lexicon,
    load_tools,
    load_trust,
)
from odin_agents.infrastructure.queue import JobQueue
from odin_agents.infrastructure.repo import make_uow
from odin_agents.settings import find_dir
from odin_common.clock import SystemClock
from odin_common.db.testing import fresh_database
from odin_common.llm.fake import FakeLLM

pytest_plugins = ["db_fixtures"]
pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture(scope="session")
async def db_url() -> str:
    return await fresh_database("odin_test_architecture")


class McpFixture:
    def __init__(self):
        self.calls = []

    async def call(self, tool, args):
        self.calls.append((tool, args))
        assert tool == "geo.nearest"
        return {
            "result": {
                "found": True,
                "distance_m": 120,
                "name": "Fixture charging station",
            },
            "source": "osm",
            "source_version": "fixture",
            "method": "geo_compute",
            "evidence": {"fixture": "isolated-db"},
        }


def collection(engine, mcp):
    catalog = find_dir("CATALOG_DIR", "catalog")
    return Ctx(
        uow=make_uow(engine),
        mcp=mcp,
        llm=FakeLLM(),
        clock=SystemClock(),
        trust=load_trust(catalog),
        tools=load_tools(find_dir("CONTRACTS_DIR", "contracts")),
        channel=CabinetChannel(),
        truth=LabelTruth(),
        lexicon=load_lexicon(catalog),
    )


async def drain(ctx, queue):
    for _ in range(30):
        job = await queue.claim()
        if job is None:
            return
        async with queue.processing(job) as owned:
            assert owned
            await queue.done(job, await run_job(ctx, job))
    raise AssertionError("неожиданно большой fan-out")


async def test_new_feature_does_not_block_search_and_background_value_appears_next_time(make_client, seeded):
    # Факты в этом тесте лежат только в odin_test_architecture, не в базе реальных отелей.
    mcp = McpFixture()
    ctx = collection(seeded, mcp)
    queue = JobQueue(seeded, "isolated-test")
    client = make_client()
    body = {
        "query": "тихий номер, рядом зарядка для электромобиля",
        "limit": 1,
        "create_missing_features": True,
    }
    first = (await client.post("/api/v1/search", json=body)).json()
    assert first["results"] and first["pending_features"][0]["status"] == "creating" and not mcp.calls
    await drain(ctx, queue)
    assert len(mcp.calls) == 1
    second = (await client.post("/api/v1/search", json={"query": "рядом зарядка для электромобиля"})).json()
    assert second["parsed"]["must"][0]["feature_code"] == "ev_charging_nearby"
    assert second["results"][0]["matches"][0]["status"] == "match"
    assert second["results"][0]["matches"][0]["value"] == 120
    assert second["results"][0]["matches"][0]["observation_ids"]
    assert len(mcp.calls) == 1
