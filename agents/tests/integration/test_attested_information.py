"""Fresh real hotelier statements are useful, typed, scoped and never independent confidence."""

import json
from uuid import UUID

import pytest
from conftest import put_hotel
from fakes import FakeMcp, make_ctx, spec_of
from odin_common.catalog import AskHotelier, ValueSchema
from odin_common.db import tables as t
from sqlalchemy import select, update

from odin_agents.application.collect_jobs import handle_verify
from odin_agents.application.hotelier_jobs import handle_answer
from odin_agents.application.ports import DeadLetter, Job


async def setup(engine, clock, *, kind="boolean", value=True, actor="hotelier", code="stroller_storage"):
    hotel, units = await put_hotel(engine)
    schema = ValueSchema(type=kind, enum_values=["soft", "firm"] if kind == "enum" else None)
    spec = spec_of("soundproofing").model_copy(
        update={
            "code": code,
            "title_ru": "Комната хранения колясок",
            "value_schema": schema,
            "ask_hotelier": AskHotelier(
                template_ru="Уточните характеристику", fields={"value": kind}, value_field="value"
            ),
        }
    )
    ctx = make_ctx(engine, FakeMcp(), clock)
    async with ctx.uow() as repo:
        await repo.insert_feature(spec)
        qid = await repo.insert_question(
            dict(
                hotel_id=hotel,
                unit_id=units["hotel"],
                feature_code=code,
                reason="missing",
                question="Уточните характеристику",
            )
        )
        await repo.update_question(
            qid, answer_text=json.dumps({"hotelier_fields": {"value": value}}), answered_by=actor, status="parsing"
        )
    return ctx, units["hotel"], qid


@pytest.mark.parametrize(
    ("kind", "value"),
    [("boolean", True), ("boolean", False), ("number", 72.5), ("enum", "soft"), ("string", "feather pillows")],
)
async def test_typed_real_answer_is_attested_without_external_data(engine, clock, kind, value):
    ctx, unit, qid = await setup(engine, clock, kind=kind, value=value)
    assert (await handle_answer(ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer")))["understood"]
    await handle_verify(ctx, Job(2, "verify", {"unit_id": unit, "feature_code": "stroller_storage"}, "verify"))
    async with ctx.uow() as repo:
        result = await repo.get_value(unit, "stroller_storage")
        claims = await repo.observations(unit, "stroller_storage")
    assert result.value == value and result.confidence == 0
    assert result.details["verification_status"] == "hotelier_attested" and result.status == "unknown"
    assert claims[0].evidence["quote"] and ctx.mcp.calls == []
    assert result.details["attestation_confidence"] == 0.95


async def test_simulator_is_never_real_attestation(engine, clock):
    ctx, unit, qid = await setup(engine, clock, actor="simulator")
    await handle_answer(ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer"))
    await handle_verify(ctx, Job(2, "verify", {"unit_id": unit, "feature_code": "stroller_storage"}, "verify"))
    async with ctx.uow() as repo:
        result = await repo.get_value(unit, "stroller_storage")
    assert result.value is None and result.details["verification_status"] == "unknown"


async def test_spec_revision_invalidates_the_old_answer(engine, clock):
    ctx, unit, qid = await setup(engine, clock)
    await handle_answer(ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer"))
    async with engine.begin() as conn:
        await conn.execute(update(t.features).where(t.features.c.code == "stroller_storage").values(version=2))
    await handle_verify(ctx, Job(2, "verify", {"unit_id": unit, "feature_code": "stroller_storage"}, "verify"))
    async with ctx.uow() as repo:
        result = await repo.get_value(unit, "stroller_storage")
    assert result.value is None and result.confidence == 0
    async with engine.connect() as conn:
        assert (await conn.execute(select(t.observations.c.value))).scalar_one() is True


async def test_answer_cannot_be_attached_to_another_hotels_unit(engine, clock):
    ctx, _, qid = await setup(engine, clock)
    _, other = await put_hotel(engine, name="Another hotel")
    async with ctx.uow() as repo:
        await repo.update_question(qid, unit_id=UUID(other["hotel"]))
    with pytest.raises(DeadLetter):
        await handle_answer(ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer"))


async def test_existing_official_fact_can_contradict_an_internal_property_claim(engine, clock):
    from odin_agents.application.ports import NewObs

    ctx, unit, qid = await setup(engine, clock)
    async with ctx.uow() as repo:
        await repo.insert_observation(
            NewObs(
                unit,
                "stroller_storage",
                False,
                "official_registry",
                "fixture-v1",
                "official_dataset",
                0.9,
                clock.now(),
                "external",
                evidence={"url": "https://example.invalid/record"},
            )
        )
    await handle_answer(ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer"))
    await handle_verify(ctx, Job(2, "verify", {"unit_id": unit, "feature_code": "stroller_storage"}, "verify"))
    async with ctx.uow() as repo:
        result = await repo.get_value(unit, "stroller_storage")
        observations = await repo.observations(unit, "stroller_storage")
    assert result.status == "conflict" and result.value is False and result.confidence == 0.9
    proof = next(o.evidence["verification"] for o in observations if o.method == "hotelier")
    assert proof["status"] == "conflict" and proof["sources"][0]["observation_id"]


async def test_vague_answer_stays_open_without_attestation(engine, clock):
    ctx, _, qid = await setup(engine, clock)
    async with ctx.uow() as repo:
        await repo.update_question(qid, answer_text="Да, возможно, наверное есть", status="parsing")
    result = await handle_answer(ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer"))
    assert result["understood"] is False
    async with ctx.uow() as repo:
        assert (await repo.get_question(qid))["status"] == "open"
