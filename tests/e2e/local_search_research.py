"""HTTP → bounded collect → fixture website → observation → verify → GET refresh.

PYTHONPATH=<repo>/agents/src:<repo>/backend/src:<repo>/backend/tests:<repo>/mcp_tools/src
uv run --directory backend pytest -c pyproject.toml ../tests/e2e/local_search_research.py
Only odin_test_search_research is touched; every HTTP/LLM source is a fixture.
"""

from pathlib import Path
from unittest.mock import AsyncMock
from uuid import UUID

import httpx
import pytest
import pytest_asyncio
from local_two_circuits import collection, drain
from local_website_quotes import YES, make_context, website_http
from odin_agents.infrastructure.files import load_specs
from odin_agents.infrastructure.queue import JobQueue
from odin_agents.infrastructure.repo import PgRepo
from odin_common.db import tables as t
from odin_common.db.testing import fresh_database
from sqlalchemy import func, select, update

pytest_plugins = ["db_fixtures"]
pytestmark = pytest.mark.asyncio
ROOT = Path(__file__).resolve().parents[2]


@pytest_asyncio.fixture(scope="session")
async def db_url():
    return await fresh_database("odin_test_search_research")


async def prepare_breakfast(engine):
    spec = next(s for s in load_specs(ROOT / "catalog") if s.code == "breakfast")
    async with engine.begin() as conn:
        await PgRepo(conn).insert_feature(spec)
        await PgRepo(conn).save_plan(spec.code, 1, [])
        await conn.execute(update(t.hotels).values(website="https://hotel.test/"))
    return spec


async def test_search_collect_verify_refresh_without_repeating_qu(make_client, seeded, monkeypatch):
    spec = await prepare_breakfast(seeded)
    client = make_client()
    first = (await client.post("/api/v1/search", json={"query": "Отель с завтраком", "limit": 1})).json()
    match = first["results"][0]["matches"][0]
    assert match["status"] == "unknown" and match["details"]["research_status"] == "queued"
    async with httpx.AsyncClient(transport=httpx.MockTransport(website_http(YES))) as http:
        ctx, bridge = make_context(seeded, spec, http, YES, YES, True, False)
        await drain(ctx, JobQueue(seeded, "fixture-search"))
    monkeypatch.setattr(
        "odin_api.application.hybrid_query.HybridQueryUnderstanding.parse",
        AsyncMock(side_effect=AssertionError("refresh repeated QU")),
    )
    updated = await client.get("/api/v1/search/" + first["query_id"])
    match = updated.json()["results"][0]["matches"][0]
    assert match["status"] == "match" and match["value"] is True
    assert match["details"]["research_status"] == "confirmed" and not match["details"]["research_active"]
    assert bridge.calls == ["text.fetch_hotel_text", "text.extract"]
    async with seeded.connect() as conn:
        row = (await conn.execute(select(t.observations).where(t.observations.c.feature_code == "breakfast"))).one()
        assert row.source == "hotel_website_quote" and row.confidence == pytest.approx(0.595)
        assert YES in str(row.evidence) and row.id == UUID(match["observation_ids"][0])
        count = (await conn.execute(select(func.count()).select_from(t.jobs))).scalar_one()
    await client.get("/api/v1/search/" + first["query_id"])
    async with seeded.connect() as conn:
        assert (await conn.execute(select(func.count()).select_from(t.jobs))).scalar_one() == count


class NoMcp:
    async def call(self, tool, args):
        raise AssertionError("hotelier-only amenity has no fixture external source")


async def test_scooter_confirmation_creates_one_scoped_feature_and_one_question(make_client, seeded):
    client = make_client()
    text = "Есть ли отдельное помещение для хранения электросамокатов?"
    first = (await client.post("/api/v1/search", json={"query": text, "limit": 1})).json()
    assert first["pending_features"][0]["status"] == "proposed"
    hotel = first["results"][0]["hotel"]["id"]
    response = await client.post("/api/v1/catalog/features", json={"text": text, "hotel_ids": [hotel]})
    assert response.status_code == 202
    ctx = collection(seeded, NoMcp())
    queue = JobQueue(seeded, "fixture-scooter")
    await drain(ctx, queue)
    refreshed = (await client.get("/api/v1/search/" + first["query_id"])).json()
    assert len(refreshed["parsed"]["must"]) == 1 and not refreshed["parsed"]["unmapped"]
    match = refreshed["results"][0]["matches"][0]
    assert match["status"] == "unknown" and match["details"]["research_status"] == "awaiting_hotelier"
    await client.post("/api/v1/search", json={"query": text, "limit": 1})
    await drain(ctx, queue)
    async with seeded.connect() as conn:
        questions = (await conn.execute(select(t.hotelier_questions))).all()
        assert len(questions) == 3  # two fixture questions + one scooter question
        assert sum(str(q.hotel_id) == hotel and q.feature_code == match["feature_code"] for q in questions) == 1
        assert (
            await conn.execute(select(func.count()).select_from(t.jobs).where(t.jobs.c.kind == "new_feature"))
        ).scalar_one() == 1
