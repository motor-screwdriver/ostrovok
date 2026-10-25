from conftest import put_hotel, put_specs
from fakes import FakeMcp, env
from helpers import drain, jobs_of, make_app, value_row
from odin_common.db import tables as t
from odin_common.llm.fake import FakeLLM
from odin_common.llm.types import LLMDeferred
from sqlalchemy import select, update

from odin_agents.application.ports import ToolError
from odin_agents.infrastructure.queue import MAX_DEFERS
from odin_agents.interface.worker import drain_one

VIEW = env({"visible": True, "share": 0.12, "from_floor": 4}, source="dsm_view")


async def enqueue_collect(app, unit_id: str, key: str) -> None:
    async with app.ctx.uow() as repo:
        await repo.enqueue("collect", {"unit_id": unit_id, "feature_code": "sea_view", "spec_version": 1}, key)


async def release(engine) -> None:
    """Сделать queued-задачи доступными для claim (бэкофф/Retry-After не ждём)."""
    async with engine.begin() as conn:
        await conn.execute(update(t.jobs).values(run_after=t.jobs.c.created_at).where(t.jobs.c.status == "queued"))


async def job_row(engine):
    async with engine.connect() as conn:
        return (await conn.execute(select(t.jobs).where(t.jobs.c.kind == "collect"))).one()


async def test_provider_retry_after_reaches_job_run_after_without_repeated_calls(engine, clock):
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    llm = FakeLLM({"plan": LLMDeferred("gemini: HTTP 429", retry_after_s=180)})
    app = make_app(engine, FakeMcp(), clock, llm=llm)
    await enqueue_collect(app, units["W"], "one")
    assert await drain_one(app)
    assert not await drain_one(app)
    job = await job_row(engine)
    # ожидание лимита — не попытка: attempts не тратятся, run_after = время восстановления
    assert job.status == "queued" and job.attempts == 0
    assert (job.run_after - job.updated_at).total_seconds() >= 180
    assert len(llm.requests) == 1


async def test_repeated_limit_waits_never_reach_dead(engine, clock):
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    llm = FakeLLM({"plan": LLMDeferred("gemini: локальный лимит запросов исчерпан", retry_after_s=60)})
    app = make_app(engine, FakeMcp(), clock, llm=llm, max_attempts=2)
    await enqueue_collect(app, units["W"], "one")

    assert await drain_one(app)  # первый defer: defers=1
    for expected in range(2, 8):  # втрое больше max_attempts: dead наступает от попыток, не от ожиданий
        app.llm_wait_until = 0.0  # квота снова доступна, воркер берёт collect — и опять упирается в лимит
        await release(engine)
        assert await drain_one(app)
        job = await job_row(engine)
        assert (job.status, job.attempts, job.payload["defers"]) == ("queued", 0, expected)


async def test_limit_wait_cap_hands_over_to_normal_retries(engine, clock):
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    llm = FakeLLM({"plan": LLMDeferred("общий лимит запросов LLM исчерпан", retry_after_s=60)})
    app = make_app(engine, FakeMcp(), clock, llm=llm, max_attempts=2)
    await enqueue_collect(app, units["W"], "one")
    assert await drain_one(app)

    async with engine.begin() as conn:  # имитируем долгую историю ожиданий
        await conn.execute(update(t.jobs).values(payload={"defers": MAX_DEFERS}))
    app.llm_wait_until = 0.0  # квота восстановилась
    await release(engine)
    assert await drain_one(app)

    job = await job_row(engine)
    assert (job.status, job.attempts, job.payload["defers"]) == ("queued", 1, MAX_DEFERS)


async def test_limit_pause_holds_collect_until_quota_back(engine, clock):
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    llm = FakeLLM({"plan": LLMDeferred("gemini: HTTP 429", retry_after_s=180)})
    app = make_app(engine, FakeMcp(), clock, llm=llm)
    await enqueue_collect(app, units["W"], "c1")
    await enqueue_collect(app, units["hotel"], "c2")

    assert await drain_one(app)  # c1 уходит в ожидание квоты, пауза включилась
    assert not await drain_one(app)  # c2 готов к запуску, но при исчерпанной квоте collect не берём
    jobs = await jobs_of(engine, "collect")
    assert [(j.status, j.attempts) for j in jobs] == [("queued", 0), ("queued", 0)]

    app.llm_wait_until = 0.0  # квота восстановилась
    assert await drain_one(app)  # c2 взят в работу и продолжил исследование
    assert len(llm.requests) == 2


async def test_blocked_source_403_completes_without_retry_and_falls_back(engine, clock):
    mcp = FakeMcp({"view.visibility": ToolError("source_unavailable", "osm: HTTP 403")})
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    app = make_app(engine, mcp, clock)
    await enqueue_collect(app, units["W"], "c1")

    assert await drain(app) == 3  # collect → verify → ask_hotelier: повторов collect нет
    job = (await jobs_of(engine, "collect"))[0]
    assert job.status == "done" and job.attempts == 0
    assert job.result["outcome"] == "source_unavailable" and len(job.result["skipped"]) == 1
    v = await value_row(engine, units["W"], "sea_view")
    assert (v.value, v.status) == (None, "unknown")  # источник закрыт → вопрос отельеру, не вечный ретрай


async def test_collect_result_outcome_found(engine, clock):
    mcp = FakeMcp({"view.visibility": VIEW})
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    app = make_app(engine, mcp, clock)
    await enqueue_collect(app, units["W"], "c1")
    await drain_one(app)
    job = (await jobs_of(engine, "collect"))[0]
    assert job.status == "done" and job.result["outcome"] == "found"
