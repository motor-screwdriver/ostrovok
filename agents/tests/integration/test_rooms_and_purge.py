"""B1/B2/B4: симулятор без правды молчит, номера наследуют вид фасада, общий вопрос о конфликте, чистка выдумок."""

import asyncio
from dataclasses import replace
from datetime import timedelta

from conftest import put_hotel, put_specs
from fakes import FakeMcp, env
from helpers import count, drain, jobs_of, make_app, value_row
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.application.collect_jobs import enqueue_verify
from odin_agents.application.orchestrator import seed_all
from odin_agents.application.ports import NewObs
from odin_agents.application.purge import invented
from odin_agents.infrastructure.files import LabelTruth
from odin_agents.infrastructure.purge import purge, simulator_answers
from odin_agents.infrastructure.repo import make_uow

NO_TAG = env({"tags": {}}, source="osm", method="osm_tag")


def obs(clock, unit: str, code: str, value, source: str = "dsm_view", method: str = "geo_compute") -> NewObs:
    return NewObs(unit, code, value, source, "v1", method, 0.8, clock.now(), f"t:{unit}:{code}:{source}")


async def put_obs(app, clock, unit: str, code: str, value, **kw) -> None:
    async with app.ctx.uow() as repo:
        await repo.insert_observation(obs(clock, unit, code, value, **kw))
        await enqueue_verify(repo, unit, code)
    await drain(app)


async def open_question(app, hotel: str, unit: str, code: str) -> str:
    async with app.ctx.uow() as repo:
        return await repo.insert_question(
            {"hotel_id": hotel, "feature_code": code, "unit_id": unit, "reason": "manual", "question": "Вопрос?"}
        )


async def answer(app, qid: str, text: str, by: str, key: str = "a1") -> None:
    async with app.ctx.uow() as repo:
        await repo.update_question(qid, answer_text=text, answered_by=by, status="parsing")
        await repo.enqueue("hotelier_answer", {"question_id": qid}, key, 10)
    await drain(app)


async def test_simulator_without_truth_leaves_question_open(engine, clock) -> None:
    await put_specs(engine, "pets_allowed")
    await put_hotel(engine)
    app = make_app(engine, FakeMcp({"knowledge.hotel_tags": NO_TAG}), clock, simulator=True)

    await seed_all(app.ctx)
    await drain(app)

    (q,) = await _questions(engine)
    assert (q.status, q.answer_text, q.answered_by) == ("open", None, None)
    (job,) = await jobs_of(engine, "simulate_hotelier")
    assert job.result == {"skipped": "нет правды в разметке"}


async def _questions(engine):
    async with engine.connect() as conn:
        return (await conn.execute(select(t.hotelier_questions))).all()


async def test_rooms_inherit_known_facade_values_idempotently(engine, clock) -> None:
    await put_specs(engine, "rooms_facing", "sunset_view")
    hotel, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    await put_obs(app, clock, units["W"], "sunset_view", True)
    qid = await open_question(app, hotel, units["W"], "rooms_facing")

    await answer(app, qid, "Это номера 501-503.", "hotelier")

    async with app.ctx.uow() as repo:
        rooms = [u for u in await repo.hotel_units(hotel) if u.level == "room"]
    assert len(rooms) == 3
    for r in rooms:
        v = await value_row(engine, r.id, "sunset_view")
        assert (v.value, v.status) == (True, "known")
    async with engine.connect() as conn:
        o = (await conn.execute(select(t.observations).where(t.observations.c.unit_id == rooms[0].id))).one()
    assert (o.source, o.method, o.evidence["derived_from"]["unit_id"]) == ("rooms_facing", "composite", units["W"])
    assert o.evidence["rooms_facing_question_id"] == qid
    before = await count(engine, t.observations)
    await answer(app, qid, "Номера 501-503, да.", "hotelier", "a2")
    assert await count(engine, t.observations) == before + 1  # только новый ответ отельера; номера не дублируются


async def test_conflict_on_feature_without_own_question_asks_generic_question(engine, clock) -> None:
    await put_specs(engine, "floors")
    hotel, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    await put_obs(app, clock, units["hotel"], "floors", 6, source="catastro", method="official_dataset")
    async with app.ctx.uow() as repo:
        await repo.insert_observation(obs(clock, units["hotel"], "floors", 4, source="osm", method="osm_tag"))
        await enqueue_verify(repo, units["hotel"], "floors")
    await drain(app)

    (q,) = await _questions(engine)
    assert q.reason == "conflict" and q.question.startswith("Источники расходятся")
    await answer(app, str(q.id), "На самом деле 6 этажей.", "hotelier")

    v = await value_row(engine, units["hotel"], "floors")
    assert (v.value, v.status) == (6, "conflict")


async def test_conflict_question_closed_when_conflict_resolves_without_answer(engine, clock) -> None:
    await put_specs(engine, "floors")
    _, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    await put_obs(app, clock, units["hotel"], "floors", 6, source="catastro", method="official_dataset")
    async with app.ctx.uow() as repo:
        await repo.insert_observation(obs(clock, units["hotel"], "floors", 4, source="osm", method="osm_tag"))
        await enqueue_verify(repo, units["hotel"], "floors")
    await drain(app)
    clock.advance(timedelta(hours=1))  # OSM исправили: новое наблюдение того же источника вытесняет старое

    fixed = replace(obs(clock, units["hotel"], "floors", 6, "osm", "osm_tag"), idempotency_key="osm-fixed")
    async with app.ctx.uow() as repo:
        await repo.insert_observation(fixed)
        await enqueue_verify(repo, units["hotel"], "floors")
    await drain(app)

    (q,) = await _questions(engine)
    assert (q.reason, q.status) == ("conflict", "closed")
    assert (await value_row(engine, units["hotel"], "floors")).has_conflict is False


async def test_purge_removes_invented_answers_rooms_and_requeues_verify(engine, clock) -> None:
    await put_specs(engine, "pets_allowed", "rooms_facing", "sunset_view")
    hotel, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    await put_obs(app, clock, units["W"], "sunset_view", True)
    q1 = await open_question(app, hotel, units["hotel"], "pets_allowed")
    q2 = await open_question(app, hotel, units["W"], "rooms_facing")
    await answer(app, q1, "Да.", "simulator", "s1")
    await answer(app, q2, "Номера 501-502.", "simulator", "s2")
    assert await count(engine, t.units, t.units.c.level == "room") == 0
    # Старые данные до запрета наследования симулятора по-прежнему можно очистить.
    async with app.ctx.uow() as repo:
        await repo.add_room_units(hotel, "W", ["501", "502"])

    async def run() -> dict[str, int]:
        async with engine.begin() as conn:
            return await purge(conn, invented(await simulator_answers(conn), LabelTruth()))

    first, second = await run(), await run()

    assert first == {"questions": 2, "observations": 2, "rooms": 2, "verify": 2}
    assert second == {"questions": 0, "observations": 0, "rooms": 0, "verify": 0}
    assert await count(engine, t.units, t.units.c.level == "room") == 0
    q = {str(r.id): r for r in await _questions(engine)}
    assert all(
        (r.status, r.answer_text, r.parsed, r.answered_by, r.answered_at) == ("open", None, None, None, None)
        for r in q.values()
    )
    await drain(app)
    assert (await value_row(engine, units["hotel"], "pets_allowed")).status == "unknown"


async def test_add_room_units_is_deduplicated_in_sql_even_when_racing(engine) -> None:
    hotel, _ = await put_hotel(engine)

    async def add() -> int:
        async with make_uow(engine)() as repo:
            return await repo.add_room_units(hotel, "W", ["501", "502", "501"])

    got = await asyncio.gather(add(), add(), add())

    assert sum(got) == 2
    assert await count(engine, t.units, t.units.c.level == "room") == 2
