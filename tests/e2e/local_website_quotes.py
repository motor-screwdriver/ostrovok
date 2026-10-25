"""collect → MCP fetch/extract → PostgreSQL observation → verify, без реальных HTTP/LLM.

Запуск: PYTHONPATH=<repo>/agents/src:<repo>/mcp_tools/src
uv run --directory mcp_tools pytest ../tests/e2e/local_website_quotes.py
"""

import json
import uuid
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
import pytest_asyncio
from odin_agents.application.collect_jobs import handle_collect, handle_verify
from odin_agents.application.context import Ctx
from odin_agents.application.ports import Job, ToolError
from odin_agents.application.simulator import CabinetChannel
from odin_agents.infrastructure.files import LabelTruth, load_specs, load_tools, load_trust
from odin_agents.infrastructure.repo import PgRepo, make_uow
from odin_common.clock import FixedClock
from odin_common.db import tables as t
from odin_common.db.session import make_engine
from odin_common.db.testing import fresh_database
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM
from odin_mcp.application.ports import Deps
from odin_mcp.application.tools_text import extract, fetch_hotel_text
from odin_mcp.domain.model import ToolFailure
from odin_mcp.infrastructure.db.store import PgStore
from odin_mcp.infrastructure.http.cache import PgCache, RedisCache
from odin_mcp.infrastructure.http.client import SourceClient
from odin_mcp.infrastructure.http.limiter import RateLimiter
from sqlalchemy import select

ROOT = Path(__file__).resolve().parents[2]
YES = "Breakfast is served daily from 7:30 to 10:30."
NO = "Our hotel does not serve breakfast."
pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture(scope="session")
async def db_url():
    return await fresh_database("odin_test_website_quotes")


@pytest_asyncio.fixture
async def engine(db_url):
    engine = make_engine(db_url)
    async with engine.begin() as conn:
        await conn.execute(t.hotels.delete())
        await conn.execute(t.features.delete())
        await conn.execute(t.jobs.delete())
    yield engine
    await engine.dispose()


async def put_target(engine):
    spec = next(s for s in load_specs(ROOT / "catalog") if s.code == "breakfast")
    hotel, unit = uuid.uuid4(), uuid.uuid4()
    async with engine.begin() as conn:
        await PgRepo(conn).insert_feature(spec)
        await conn.execute(
            t.hotels.insert().values(
                id=hotel,
                name="Isolated website fixture",
                lat=41.38,
                lon=2.19,
                geom="SRID=25831;POINT(430000 4582000)",
                website="https://hotel.test/",
            )
        )
        await conn.execute(t.units.insert().values(id=unit, hotel_id=hotel, level="hotel", label="отель"))
        await PgRepo(conn).save_plan("breakfast", 1, [])
    return spec, unit


class Bridge:
    def __init__(self, deps):
        self.deps, self.calls = deps, []

    async def call(self, tool, args):
        self.calls.append(tool)
        try:
            handler = {"text.fetch_hotel_text": fetch_hotel_text, "text.extract": extract}[tool]
            return (await handler(self.deps, args)).to_dict()
        except ToolFailure as exc:
            raise ToolError(exc.code, exc.message) from exc


def decision(tool, args, observe):
    return {
        "action": "call",
        "observe": observe,
        "reason": "fixture",
        "step": {
            "tool": tool,
            "args_json": json.dumps(args),
            "value_path": "result.items",
            "transform": None,
            "details_paths_json": "{}",
        },
    }


def make_context(engine, spec, http, text, quote, value, keywords):
    clock = FixedClock(datetime(2026, 10, 25, tzinfo=UTC))
    source = SourceClient(http, RedisCache(None), PgCache(None), RateLimiter({}), now=clock.now, sleep=no_sleep)
    response = (
        LLMUnavailable("fixture quota")
        if keywords
        else {"items": [{"feature_code": "breakfast", "value": value, "quote": quote}]}
    )
    deps = Deps(
        store=PgStore(engine),
        rasters=SimpleNamespace(),
        sources=source,
        now=clock.now,
        llm=FakeLLM({"extract": response}),
        features={"breakfast": spec},
    )
    steps = iter(
        [
            decision("text.fetch_hotel_text", {"unit_id": "{unit_id}"}, False),
            decision(
                "text.extract", {"unit_id": "{unit_id}", "feature_codes": ["breakfast"], "path": "/breakfast"}, True
            ),
        ]
    )
    bridge = Bridge(deps)
    ctx = Ctx(
        uow=make_uow(engine),
        mcp=bridge,
        llm=FakeLLM({"enrich_step": lambda _: next(steps)}),
        clock=clock,
        trust=load_trust(ROOT / "catalog"),
        tools=load_tools(ROOT / "contracts"),
        channel=CabinetChannel(),
        truth=LabelTruth(),
        adaptive_collection=True,
        enrichment_turns=2,
    )
    return ctx, bridge


@pytest.mark.parametrize(
    ("text", "quote", "value", "keywords", "status", "observations", "conf"),
    [
        (YES, YES, True, False, "known", 1, 0.595),
        (YES, YES, True, True, "known", 1, 0.595),
        (NO, NO, False, False, "known", 1, 0.595),
        (YES, "", True, False, "unknown", 0, 0),
        (YES, "Our hotel serves a different breakfast.", True, False, "unknown", 0, 0),
        (NO, "serve breakfast", True, False, "unknown", 0, 0),
        ("Breakfast buffet", "Breakfast buffet", True, True, "unknown", 1, 0.385),
        ("Breakfast is not included.", "Breakfast is not included.", False, False, "unknown", 1, 0.385),
        (
            "Breakfast is served only on weekends.",
            "Breakfast is served only on weekends.",
            True,
            False,
            "unknown",
            1,
            0.385,
        ),
        (YES + " " + NO, YES, True, False, "unknown", 0, 0),
        (None, "", True, False, "unknown", 0, 0),
    ],
)
async def test_breakfast_collect_verify(engine, monkeypatch, text, quote, value, keywords, status, observations, conf):
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "1")
    spec, unit = await put_target(engine)
    async with httpx.AsyncClient(transport=httpx.MockTransport(website_http(text))) as client:
        ctx, bridge = make_context(engine, spec, client, text, quote, value, keywords)
        payload = {"unit_id": str(unit), "feature_code": "breakfast", "spec_version": 1}
        collected = await handle_collect(ctx, Job(1, "collect", payload, "fixture", max_attempts=1))
        verified = await handle_verify(ctx, Job(2, "verify", payload, "verify"))
    assert bridge.calls == ["text.fetch_hotel_text", "text.extract"]
    assert collected["observations"] == observations and verified["status"] == status
    async with engine.connect() as conn:
        rows = (await conn.execute(select(t.observations))).all()
        final = (await conn.execute(select(t.feature_values))).one()
    assert len(rows) == observations and final.confidence == pytest.approx(conf)
    if rows:
        check_evidence(rows[0], final, quote, value, status)


def check_evidence(obs, final, quote, value, status):
    assert obs.value is value and obs.method == "text_extract"
    assert obs.evidence["quote"] == quote and obs.evidence["url"] == "https://hotel.test/breakfast"
    assert obs.id in final.observation_ids and obs.confidence == pytest.approx(final.confidence)
    if status == "known":
        assert obs.source == "hotel_website_quote"
        proof = obs.evidence["claim_validation"]
        assert proof["quote"] in proof["context"] and proof["value"] is value
        assert proof["document_sha256"] == obs.evidence["document_sha256"]
        assert final.value is value and final.next_check_at is not None
    else:
        assert obs.source == "hotel_website_keywords" and "claim_validation" not in obs.evidence


def website_http(text):
    def http(request):
        if text is None:
            raise httpx.ConnectError("fixture unavailable")
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /")
        return httpx.Response(200, text=f"<p>{text}</p>" if request.url.path == "/breakfast" else "<p>Hotel</p>")

    return http


async def no_sleep(_):
    return None
