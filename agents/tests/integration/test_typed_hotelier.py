"""Полный путь текстового ответа с неверно описанным полем вопроса → типизированный факт."""

import pytest
from conftest import put_hotel
from fakes import FakeMcp, spec_of
from helpers import count, drain, make_app, value_row
from odin_common.catalog import AskHotelier
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.application.hotelier_jobs import handle_answer
from odin_agents.application.ports import Job


@pytest.mark.parametrize(
    ("answer", "expected"), [("Да, завтрак есть.", True), ("Нет, завтрака нет.", False), ("Не знаю, уточню.", None)]
)
async def test_answer_is_validated_by_feature_schema_and_keeps_original_evidence(engine, clock, answer, expected):
    hotel, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    spec = spec_of("breakfast").model_copy(
        update={
            "ask_hotelier": AskHotelier(
                template_ru="Есть ли завтрак?", fields={"available": "Да/Нет"}, value_field="available"
            )
        }
    )
    async with app.ctx.uow() as repo:
        await repo.insert_feature(spec)
        qid = await repo.insert_question(
            {
                "hotel_id": hotel,
                "unit_id": units["hotel"],
                "feature_code": "breakfast",
                "question": "Есть ли завтрак?",
                "reason": "missing",
            }
        )
        await repo.update_question(qid, answer_text=answer, answered_by="hotelier", status="parsing")
    result = await handle_answer(app.ctx, Job(1, "hotelier_answer", {"question_id": qid}, "answer"))
    assert result["understood"] is (expected is not None)
    await drain(app)
    if expected is None:
        assert await count(engine, t.observations) == 0
    else:
        value = await value_row(engine, units["hotel"], "breakfast")
        assert value.value is expected and value.status == "unknown"
        assert value.details["verification_status"] == "hotelier_attested"
        async with engine.connect() as conn:
            obs = (await conn.execute(select(t.observations))).one()
        assert obs.value is expected and obs.evidence["quote"] == answer
        assert obs.evidence["verification"]["status"] == "insufficient_evidence"
