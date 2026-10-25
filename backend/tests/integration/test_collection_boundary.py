"""Поиск не ходит за фактами в MCP и передаёт в очередь ограниченный охват."""

from datetime import timedelta

from fixtures import NOW, uid
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import jobs, observations
from odin_common.llm.fake import FakeLLM
from sqlalchemy import select, update

from odin_api.infrastructure.catalog_repo import CatalogRepo


async def test_default_search_makes_no_llm_or_mcp_calls_even_with_dates(make_client, monkeypatch):
    async def forbidden(*args, **kwargs):
        raise AssertionError("Поиск не должен вызывать MCP")

    monkeypatch.setattr("odin_api.infrastructure.mcp_events.McpEvents.events", forbidden)
    llm = FakeLLM()
    client = make_client(llm=llm, mcp_url="http://127.0.0.1:1")
    reply = await client.post("/api/v1/search", json={"query": "тихая сторона у моря", "date_from": "2026-11-01"})
    assert reply.status_code == 200 and reply.json()["results"]
    assert llm.requests == []
    assert any(s["observation_ids"] for s in reply.json()["results"][0]["explanation"]["sentences"])


async def test_new_feature_job_contains_only_returned_hotels(client, seeded):
    reply = await client.post(
        "/api/v1/search",
        json={"query": "тихая сторона, рядом зарядка для электромобиля", "limit": 1, "create_missing_features": True},
    )
    body = reply.json()
    assert reply.status_code == 200 and body["pending_features"][0]["status"] == "creating"
    async with seeded.connect() as conn:
        payload = (await conn.execute(select(jobs.c.payload).where(jobs.c.kind == "new_feature"))).scalar_one()
    assert set(payload["hotel_ids"]) == {r["hotel"]["id"] for r in body["results"] + body["needs_verification"]}


async def test_search_masks_simulated_facts_without_deleting_evidence(client, seeded):
    async with seeded.begin() as conn:
        await conn.execute(
            update(observations)
            .where(observations.c.unit_id == uid("h1.W"), observations.c.feature_code == "quiet_side")
            .values(evidence={"answered_by": "simulator"})
        )
    body = (await client.post("/api/v1/search", json={"query": "тихая сторона"})).json()
    h1 = next(r for r in body["needs_verification"] if r["hotel"]["id"] == str(uid("h1")))
    assert h1["matches"][0]["status"] == "unknown"
    assert h1["matches"][0]["value"] is None and h1["matches"][0]["observation_ids"] == []
    detail = (await client.get(f"/api/v1/hotels/{uid('h1')}")).json()
    quiet = next(
        f for f in detail["features"] if f["unit_id"] == str(uid("h1.W")) and f["feature_code"] == "quiet_side"
    )
    assert quiet["status"] == "unknown" and quiet["observations"][0]["evidence"]["answered_by"] == "simulator"


async def test_expired_known_value_is_labelled_stale_before_scheduler_runs(client, seeded):
    async with seeded.begin() as conn:
        await conn.execute(
            update(fv)
            .where(fv.c.unit_id == uid("h1.W"), fv.c.feature_code == "quiet_side")
            .values(next_check_at=NOW - timedelta(days=1))
        )
    body = (await client.post("/api/v1/search", json={"query": "тихая сторона"})).json()
    h1 = next(r for r in body["needs_verification"] if r["hotel"]["id"] == str(uid("h1")))
    assert h1["matches"][0]["details"]["knowledge_status"] == "stale"
    assert "устарели" in h1["explanation"]["text"]


async def test_missing_collection_is_scoped_and_coalesced(seeded):
    repo = CatalogRepo(seeded)
    for _ in range(2):
        await repo.enqueue_missing([(str(uid("h5")), "pets_allowed")])
    async with seeded.connect() as conn:
        rows = (await conn.execute(select(jobs).where(jobs.c.kind == "collect"))).all()
    assert len(rows) == 1 and rows[0].payload["unit_id"] == str(uid("h5.hotel"))


async def test_new_feature_daily_limit_rejects_without_enabling_collection(seeded):
    repo = CatalogRepo(seeded)
    for i in range(21):
        await repo.enqueue_new_feature(f"r{i}", "рядом зарядка для электромобиля", [])
    row = await repo.request_job("r20")
    assert row["status"] == "done" and row["result"]["status"] == "rejected"
