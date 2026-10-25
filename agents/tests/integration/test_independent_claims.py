"""Synthetic demos through real PostgreSQL, answer parsing, MCP fake, verification and API views."""

from uuid import UUID

import pytest
from conftest import put_hotel, put_specs
from fakes import FakeMcp, env, make_ctx
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.application.collect_jobs import handle_verify
from odin_agents.application.hotelier_jobs import handle_answer, handle_ask
from odin_agents.application.ports import Job


async def submit(engine, clock, code, text, response):
    await put_specs(engine, code)
    hotel, units = await put_hotel(engine)
    ctx = make_ctx(engine, FakeMcp(response), clock)
    uid = units["W"] if code == "quiet_side" else units["hotel"]
    async with ctx.uow() as repo:
        qid = await repo.insert_question(
            dict(
                hotel_id=hotel,
                feature_code=code,
                unit_id=uid,
                reason="manual",
                question="Уточните характеристику",
                answer_text=text,
                answered_by="hotelier",
            )
        )
    result = await handle_answer(ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer"))
    assert result["understood"] is True
    result = await handle_verify(ctx, Job(2, "verify", {"unit_id": uid, "feature_code": code}, "verify"))
    async with engine.connect() as conn:
        rows = (await conn.execute(select(t.observations).where(t.observations.c.unit_id == UUID(uid)))).all()
    claim = next(o for o in rows if o.method == "hotelier")
    return ctx, uid, rows, claim, result


async def test_demo_1_metro_exaggeration_keeps_both_and_deduplicates_question(engine, clock):
    response = env({"minutes": 17, "distance_m": 1200, "target_name": "Synthetic Metro"}, source="graphhopper")
    response["evidence"] = {
        "profile": "foot",
        "params": {"synthetic": True},
        "route_geometry": {"coordinates": [[2.1, 41.3], [2.2, 41.4]]},
    }
    ctx, uid, rows, claim, result = await submit(
        engine, clock, "walk_to_metro", "До метро 5 минут пешком", {"route.walk_route": response}
    )
    assert result["status"] == "conflict" and result["value"] == 17
    assert claim.value == 5 and claim.evidence["quote"] == "До метро 5 минут пешком"
    assert claim.evidence["verification"]["status"] == "conflict"
    assert {o.value for o in rows} == {5, 17}
    assert len(ctx.mcp.calls) == 1
    async with ctx.uow() as repo:
        unit = await repo.get_unit(uid)
    job = Job(
        3,
        "ask_hotelier",
        dict(hotel_id=unit.hotel_id, unit_id=uid, feature_code="walk_to_metro", reason="conflict"),
        "ask",
    )
    assert "question_id" in await handle_ask(ctx, job)
    assert "skipped" in await handle_ask(ctx, job)
    await handle_verify(ctx, Job(4, "verify", {"unit_id": uid, "feature_code": "walk_to_metro"}, "again"))
    assert len(ctx.mcp.calls) == 1


async def test_demo_2_parking_confirmation_has_independent_evidence(engine, clock):
    response = env(
        {"tags": {"parking": "yes", "parking:fee": "no", "parking:ownership": "private"}, "osm_id": "node/synthetic"},
        method="osm_tag",
    )
    response["evidence"] = {"identity_verified": True, "url": "https://example.invalid/synthetic-parking"}
    _, _, rows, claim, result = await submit(
        engine, clock, "parking", "Да, есть собственная бесплатная парковка", {"knowledge.hotel_tags": response}
    )
    assert claim.evidence["verification"]["status"] == "confirmed"
    assert result["status"] == "known" and result["value"] is True
    assert result["version"] == 1 and len(rows) == 2
    assert next(o for o in rows if o.method == "osm_tag").confidence == pytest.approx(0.6)


@pytest.mark.parametrize(
    "response", [env({"tags": {}}, method="osm_tag"), env({"tags": {"parking": "yes"}}, method="osm_tag")]
)
async def test_missing_tags_or_identity_never_contradict(engine, clock, response):
    _, _, _, claim, result = await submit(
        engine, clock, "parking", "Да, есть парковка", {"knowledge.hotel_tags": response}
    )
    assert claim.evidence["verification"]["status"] == "insufficient_evidence"
    assert result["status"] == "unknown" and result["value"] is True
    assert result["ask"] is None


async def test_unavailable_source_is_separate_from_conflict(engine, clock):
    from odin_agents.application.ports import ToolError

    _, _, _, claim, result = await submit(
        engine,
        clock,
        "walk_to_metro",
        "До метро 5 минут пешком",
        {"route.walk_route": ToolError("source_unavailable", "HTTP 403")},
    )
    proof = claim.evidence["verification"]
    assert proof["status"] == "insufficient_evidence" and proof["technical_errors"]
    assert result["status"] == "unknown"


async def test_beach_metres_are_preserved_without_becoming_minutes(engine, clock):
    response = env({"minutes": 9, "distance_m": 650, "target_name": "Synthetic Beach"}, source="graphhopper")
    response["evidence"] = {"profile": "foot"}
    _, _, _, claim, result = await submit(
        engine, clock, "walk_to_beach", "До пляжа 200 метров", {"route.walk_route": response}
    )
    assert claim.value is None and claim.details["claim"]["unit"] == "m"
    assert claim.evidence["verification"]["claim"]["value"] == 200
    assert result["value"] == 9 and result["status"] == "conflict"
