"""Author/save/deduplicate/scope fixtures; no running main worker or external tools."""

import pytest
from conftest import put_hotel, put_specs
from fakes import FakeMcp, spec_of
from helpers import count, jobs_of, make_app
from odin_common.catalog import FeatureSpec
from odin_common.db import tables as t
from odin_common.llm.fake import FakeLLM
from odin_common.llm.types import LLMRefused
from sqlalchemy import select

from odin_agents.application.new_feature import handle_new_feature
from odin_agents.application.orchestrator import handle_fan_out
from odin_agents.application.ports import Job


def stroller():
    data = spec_of("breakfast").model_dump(mode="json")
    data.update(
        code="stroller_storage_room",
        title_ru="Наличие запираемой комнаты для хранения детских колясок",
        description_ru="Есть ли в отеле запираемая комната для хранения детских колясок",
        tool_hints=[],
        query={"synonyms_ru": ["детские коляски", "коляски"]},
    )
    return FeatureSpec.model_validate(data)


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("Можно с собакой до 20 кг?", "pets_allowed"),
        ("Сколько минут пешком до метро?", "walk_to_metro"),
        ("Есть ли запираемая комната для детских колясок?", "stroller_storage_room"),
    ],
)
async def test_existing_spec_reused_without_llm_or_duplicate_questions(engine, clock, text, code):
    await put_specs(engine, "pets_allowed", "walk_to_metro")
    hotel, _ = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    async with app.ctx.uow() as repo:
        await repo.insert_feature(stroller())
    result = await handle_new_feature(app.ctx, Job(1, "new_feature", {"text": text, "hotel_ids": [hotel]}, "nf"))
    assert result["status"] == "ready" and result["reused"] and result["feature_code"] == code
    assert await count(engine, t.features) == 3 and await count(engine, t.hotelier_questions) == 0
    assert not app.ctx.llm.requests and len(await jobs_of(engine, "fan_out")) <= 1


@pytest.mark.parametrize(
    "text", ["Есть ли парковка в отеле?", "Парковка", "парковкой", "Есть ли место для хранения электросамокатов?"]
)
async def test_invalid_llm_uses_validated_fallback_and_saves_one_scoped_spec(engine, clock, text):
    hotel, _ = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    app.ctx.llm = FakeLLM({"feature_author": {"code": "invalid"}})
    result = await handle_new_feature(app.ctx, Job(1, "new_feature", {"text": text, "hotel_ids": [hotel]}, "nf"))
    assert result["status"] == "computing" and len(app.ctx.llm.requests) == 2
    assert await count(engine, t.features) == 1
    async with engine.connect() as conn:
        row = (await conn.execute(select(t.features))).one()
    spec = FeatureSpec.model_validate(row.spec)
    if "парков" in text.lower():
        assert spec.code == "parking_available" and spec.tool_hints[0].value_path == "result.tags.parking"
    assert len(await jobs_of(engine, "fan_out")) == 1
    second = await handle_new_feature(app.ctx, Job(2, "new_feature", {"text": text, "hotel_ids": [hotel]}, "nf2"))
    assert second["reused"] and await count(engine, t.features) == 1
    assert len(await jobs_of(engine, "fan_out")) == 1 and len(app.ctx.llm.requests) == 2
    fanout = (await jobs_of(engine, "fan_out"))[0]
    await handle_fan_out(app.ctx, Job(fanout.id, "fan_out", fanout.payload, fanout.idempotency_key))
    assert len(await jobs_of(engine, "collect")) == 1 and not app.ctx.mcp.calls


async def test_technical_error_is_failed_while_explicit_provider_refusal_is_rejected(engine, clock, monkeypatch):
    app = make_app(engine, FakeMcp(), clock)
    app.ctx.llm = FakeLLM({"feature_author": {"code": "invalid"}})
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    job = Job(1, "new_feature", {"text": "Парковка"}, "nf")
    result = await handle_new_feature(app.ctx, job)
    assert result["status"] == "failed" and result["feature_code"] is None
    app.ctx.llm = FakeLLM({"feature_author": LLMRefused("provider safety refusal")})
    result = await handle_new_feature(app.ctx, job)
    assert result["status"] == "rejected"
    assert await count(engine, t.features) == 0 and not await jobs_of(engine, "fan_out")
