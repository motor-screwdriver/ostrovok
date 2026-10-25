from datetime import timedelta
from uuid import UUID

from conftest import put_hotel, put_specs
from fakes import FakeMcp, env
from helpers import count, drain, jobs_of, make_app, value_row
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.application.orchestrator import seed_all
from odin_agents.infrastructure.files import LabelTruth

NO_TAG = env({"tags": {}}, source="osm", method="osm_tag")


async def questions(engine):
    async with engine.connect() as conn:
        return (await conn.execute(select(t.hotelier_questions))).all()


async def answer(app, qid: str, text: str, key: str = "a1") -> None:
    async with app.ctx.uow() as repo:
        await repo.update_question(qid, answer_text=text, answered_by="hotelier", status="parsing")
        await repo.enqueue("hotelier_answer", {"question_id": qid}, key, 10)
    await drain(app)


async def start(engine, clock, truth_value=None, **kw):
    await put_specs(engine, "pets_allowed")
    hotel, units = await put_hotel(engine)
    if truth_value is not None:
        kw["truth"] = LabelTruth({(hotel, "hotel", "pets_allowed"): truth_value})
    app = make_app(engine, FakeMcp({"knowledge.hotel_tags": NO_TAG}), clock, **kw)
    await seed_all(app.ctx)
    await drain(app)
    return hotel, units, app


async def test_missing_data_opens_one_question_with_template_text(engine, clock) -> None:
    _, units, app = await start(engine, clock)

    (q,) = await questions(engine)
    assert (q.status, q.reason, q.unit_id) == ("open", "missing", UUID(units["hotel"]))
    assert "животными" in q.question
    assert (await value_row(engine, units["hotel"], "pets_allowed")).status == "unknown"
    await seed_all(app.ctx)
    await drain(app)
    assert len(await questions(engine)) == 1  # повторный засев вопрос не дублирует


async def test_hotelier_answer_is_saved_but_requires_independent_confirmation(engine, clock) -> None:
    _, units, app = await start(engine, clock)
    (q,) = await questions(engine)

    await answer(app, str(q.id), "Да, но только собаки до 8 кг, 15 € в сутки.")

    v = await value_row(engine, units["hotel"], "pets_allowed")
    assert (v.value, v.status) == (True, "unknown")
    async with engine.connect() as conn:
        claim = (await conn.execute(select(t.observations).where(t.observations.c.method == "hotelier"))).one()
    assert claim.details["max_weight_kg"] == 8 and claim.details["fee_eur_per_night"] == 15
    assert claim.evidence["verification"]["status"] == "insufficient_evidence"
    q = next(q for q in await questions(engine) if q.status == "answered")
    assert q.status == "answered" and q.parsed["understood"] is True


async def test_vague_answer_keeps_question_open_and_writes_no_observation(engine, clock) -> None:
    _, units, app = await start(engine, clock)
    (q,) = await questions(engine)
    before = await count(engine, t.observations)

    await answer(app, str(q.id), "Ну, смотря какая собака…")

    (q,) = await questions(engine)
    assert (q.status, q.parsed["understood"]) == ("open", False)
    assert await count(engine, t.observations) == before


async def test_later_hotelier_answer_overrides_earlier_and_history_keeps_both(engine, clock) -> None:
    _, units, app = await start(engine, clock)
    (q,) = await questions(engine)
    await answer(app, str(q.id), "Да, можно.", "a1")
    clock.advance(timedelta(days=1))

    await answer(app, str(q.id), "Нет, к сожалению, животных не принимаем.", "a2")

    v = await value_row(engine, units["hotel"], "pets_allowed")
    assert (v.value, v.status, v.has_conflict) == (False, "unknown", False)
    hist = await count(engine, t.feature_value_history, t.feature_value_history.c.unit_id == units["hotel"])
    assert hist == 3  # Неподтверждённые ответы не меняют итоговый факт


async def test_simulator_answers_question_from_labels_and_its_answer_is_parsed(engine, clock) -> None:
    _, units, app = await start(engine, clock, truth_value=True, simulator=True)

    (q,) = await questions(engine)
    assert q.answer_text and q.answered_by == "simulator"
    assert q.parsed is not None
    v = await value_row(engine, units["hotel"], "pets_allowed")
    if q.parsed["understood"]:  # персона может ответить расплывчато или ошибиться — значение следует разбору
        assert (q.status, v.value, v.status) == ("answered", None, "unknown")
    else:
        assert (q.status, v.status) == ("open", "unknown")


async def test_fact_review_with_stale_version_finishes_as_version_conflict(engine, clock) -> None:
    _, units, app = await start(engine, clock)
    (q,) = await questions(engine)
    await answer(app, str(q.id), "Да.")
    hotel = str((await questions(engine))[0].hotel_id)
    payload = {
        "hotel_id": hotel,
        "feature_code": "pets_allowed",
        "unit_id": units["hotel"],
        "action": "correct",
        "value": False,
        "expected_version": 0,
    }
    async with app.ctx.uow() as repo:
        await repo.enqueue("fact_review", payload, "r1", 10)

    await drain(app)

    (job,) = await jobs_of(engine, "fact_review")
    assert job.status == "done" and job.result["status"] == "version_conflict"
    assert (await value_row(engine, units["hotel"], "pets_allowed")).value is True


async def test_fact_review_correct_with_current_version_changes_value(engine, clock) -> None:
    _, units, app = await start(engine, clock)
    (q,) = await questions(engine)
    await answer(app, str(q.id), "Да.")
    cur = await value_row(engine, units["hotel"], "pets_allowed")
    clock.advance(timedelta(hours=1))
    payload = {
        "hotel_id": str(q.hotel_id),
        "feature_code": "pets_allowed",
        "unit_id": units["hotel"],
        "action": "correct",
        "text": "Нет, уже не принимаем",
        "expected_version": cur.version,
    }
    async with app.ctx.uow() as repo:
        await repo.enqueue("fact_review", payload, "r1", 10)

    await drain(app)

    v = await value_row(engine, units["hotel"], "pets_allowed")
    assert (v.value, v.status) == (False, "unknown")


async def test_simulator_repeating_same_answer_does_not_leave_question_in_parsing(engine, clock) -> None:
    _, _, app = await start(engine, clock, truth_value=True, simulator=True)
    (q,) = await questions(engine)
    status = q.status
    async with app.ctx.uow() as repo:
        await repo.enqueue("simulate_hotelier", {"question_id": str(q.id)}, "sim:again", 10)

    await drain(app)

    (q,) = await questions(engine)
    assert q.status == status and q.status != "parsing"
