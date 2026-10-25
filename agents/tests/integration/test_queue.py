import asyncio

import pytest
from odin_common.db import tables as t
from sqlalchemy import select, text, update

from odin_agents.infrastructure.queue import MAX_DEFERS, JobQueue
from odin_agents.infrastructure.repo import make_uow


async def add(engine, key: str, priority: int = 100, kind: str = "collect", max_attempts: int = 5) -> bool:
    async with make_uow(engine, max_attempts)() as repo:
        return await repo.enqueue(kind, {"k": key}, key, priority)


async def row(engine, key: str):
    async with engine.connect() as conn:
        return (await conn.execute(select(t.jobs).where(t.jobs.c.idempotency_key == key))).one()


async def test_enqueue_same_key_twice_creates_one_job(engine) -> None:
    first, second = await add(engine, "a"), await add(engine, "a")

    assert (first, second) == (True, False)


async def test_claim_two_workers_in_parallel_never_take_same_job(engine) -> None:
    for i in range(20):
        await add(engine, f"j{i}")
    w1, w2 = JobQueue(engine, "w1"), JobQueue(engine, "w2")

    async def drain(q: JobQueue) -> list[int]:
        ids = []
        while (job := await q.claim()) is not None:
            ids.append(job.id)
            await asyncio.sleep(0)
        return ids

    a, b = await asyncio.gather(drain(w1), drain(w2))

    assert sorted(a + b) == list(range(1, 21))
    assert not set(a) & set(b)


async def test_claim_single_job_second_worker_gets_nothing(engine) -> None:
    await add(engine, "only")
    got = await asyncio.gather(JobQueue(engine, "w1").claim(), JobQueue(engine, "w2").claim())

    assert sorted(g is None for g in got) == [False, True]


async def test_claim_orders_by_priority_then_id(engine) -> None:
    await add(engine, "low", 200)
    await add(engine, "high", 10)
    await add(engine, "mid", 100)
    q = JobQueue(engine, "w")

    keys = [(await q.claim()).key for _ in range(3)]

    assert keys == ["high", "mid", "low"]


async def test_fail_returns_job_with_attempts_plus_one_and_delay(engine) -> None:
    await add(engine, "x")
    q = JobQueue(engine, "w")
    job = await q.claim()

    status = await q.fail(job, "boom")

    r = await row(engine, "x")
    assert (status, r.status, r.attempts, r.last_error) == ("queued", "queued", 1, "boom")
    assert await q.claim() is None  # бэкофф: run_after в будущем


async def test_fail_at_max_attempts_goes_to_dead_letter(engine) -> None:
    await add(engine, "x", max_attempts=2)
    q = JobQueue(engine, "w")
    for _ in range(2):
        async with engine.begin() as conn:
            await conn.execute(update(t.jobs).values(run_after=text("now()")))
        job = await q.claim()
        status = await q.fail(job, "boom")

    r = await row(engine, "x")
    assert (status, r.status, r.attempts) == ("dead", "dead", 2)


async def test_fail_dead_flag_skips_retries(engine) -> None:
    await add(engine, "x")
    q = JobQueue(engine, "w")

    await q.fail(await q.claim(), "нет смысла повторять", dead=True)

    assert (await row(engine, "x")).status == "dead"


async def test_defer_waits_quota_without_spending_attempts(engine) -> None:
    await add(engine, "x")
    q = JobQueue(engine, "w")
    job = await q.claim()

    status = await q.defer(job, "gemini: локальный лимит запросов исчерпан", 180)

    r = await row(engine, "x")
    assert (status, r.status, r.attempts, r.payload["defers"]) == ("queued", "queued", 0, 1)
    assert (r.run_after - r.updated_at).total_seconds() >= 180
    assert await q.claim() is None  # ждём восстановления квоты, не крутим повтор


async def test_defer_longer_than_a_day_spends_attempts(engine) -> None:
    await add(engine, "x")
    q = JobQueue(engine, "w")
    job = await q.claim()

    status = await q.defer(job, "wait", 86401)  # дольше суток ждать смысла нет

    r = await row(engine, "x")
    assert (status, r.status, r.attempts) == ("queued", "queued", 1)


async def test_defer_counter_cap_hands_over_to_fail(engine) -> None:
    await add(engine, "x")
    q = JobQueue(engine, "w")

    async with engine.begin() as conn:
        await conn.execute(update(t.jobs).values(payload={"defers": MAX_DEFERS}))
    status = await q.defer(await q.claim(), "wait", 60)

    r = await row(engine, "x")
    assert (status, r.status, r.attempts) == ("queued", "queued", 1)


async def test_claim_skip_filters_kinds(engine) -> None:
    await add(engine, "c", kind="collect")
    await add(engine, "v", kind="verify")
    q = JobQueue(engine, "w")

    claimed = [(await q.claim(skip=("collect", "composite"))).key]
    claimed.append(await q.claim(skip=("collect", "composite")))

    assert claimed == ["v", None]
    async with engine.begin() as conn:
        await conn.execute(update(t.jobs).values(run_after=text("now()")))
    assert (await q.claim()).key == "c"  # без skip — обычный порядок


async def test_done_clears_last_error(engine) -> None:
    await add(engine, "x")
    q = JobQueue(engine, "w")
    await q.fail(await q.claim(), "boom")
    async with engine.begin() as conn:
        await conn.execute(update(t.jobs).values(run_after=text("now()")))

    await q.done(await q.claim(), {"ok": True})

    assert (await row(engine, "x")).last_error is None


@pytest.mark.parametrize(("age_s", "expected"), [(10, "running"), (1000, "queued")])
async def test_requeue_stale_returns_only_jobs_past_lease(engine, age_s, expected) -> None:
    await add(engine, "x")
    q = JobQueue(engine, "w", lease_s=300)
    await q.claim()
    async with engine.begin() as conn:
        await conn.execute(update(t.jobs).values(locked_at=text(f"now() - interval '{age_s} seconds'")))

    n = await q.requeue_stale()

    r = await row(engine, "x")
    assert (r.status, n) == (expected, int(expected == "queued"))
    assert r.attempts == int(expected == "queued")


async def test_done_stores_result_and_depth_counts_by_kind_status(engine) -> None:
    await add(engine, "x")
    await add(engine, "y", kind="verify")
    q = JobQueue(engine, "w")
    job = await q.claim()

    await q.done(job, {"ok": True})

    assert (await row(engine, "x")).result == {"ok": True}
    assert sorted(await q.depth()) == [("collect", "done", 1), ("verify", "queued", 1)]
