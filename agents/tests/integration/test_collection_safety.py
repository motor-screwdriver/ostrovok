"""Регрессии lease, идемпотентности, scoped fan-out и строгой верификации."""

import asyncio
from dataclasses import replace

from conftest import put_hotel, put_specs
from fakes import FakeMcp
from helpers import count, drain, make_app, value_row
from odin_common.db import tables as t
from sqlalchemy import text, update

from odin_agents.application.collect_jobs import handle_verify
from odin_agents.application.new_feature import handle_new_feature
from odin_agents.application.orchestrator import handle_fan_out
from odin_agents.application.ports import Job, NewObs
from odin_agents.infrastructure.queue import JobQueue
from odin_agents.infrastructure.repo import PgRepo


async def test_live_handler_is_not_reclaimed_after_lease_and_old_owner_cannot_finish(engine):
    async with engine.begin() as conn:
        await PgRepo(conn).enqueue("verify", {}, "lease")
    first, second = JobQueue(engine, "one"), JobQueue(engine, "two")
    job = await first.claim()
    async with first.processing(job) as owned:
        assert owned
        async with engine.begin() as conn:
            await conn.execute(update(t.jobs).values(locked_at=text("now() - interval '1 hour'")))
        assert await second.requeue_stale() == 0
        assert await second.claim() is None
    assert await second.requeue_stale() == 1
    reclaimed = await second.claim()
    await first.done(job, {"wrong": True})
    assert (await second.depth()) == [("verify", "running", 1)]
    await second.done(reclaimed, {"ok": True})


async def test_collect_coalesces_refresh_tokens_while_active(engine):
    async def enqueue(token):
        async with engine.begin() as conn:
            return await PgRepo(conn).enqueue("collect", {"unit_id": "u", "feature_code": "breakfast"}, token)

    created = await asyncio.gather(*(enqueue(f"r{i}") for i in range(8)))
    assert sum(created) == 1


async def test_fanout_keeps_unit_scope_and_caps_legacy_unscoped_jobs(engine, clock):
    await put_specs(engine, "breakfast")
    targets = [await put_hotel(engine, f"Hotel {i}") for i in range(23)]
    app = make_app(engine, FakeMcp(), clock)
    scoped = await handle_fan_out(
        app.ctx, Job(1, "fan_out", {"feature_code": "breakfast", "unit_id": targets[-1][1]["hotel"]}, "scope")
    )
    assert scoped == {"units": 1, "collect_jobs": 1}
    unscoped = await handle_fan_out(app.ctx, Job(2, "fan_out", {"feature_code": "breakfast"}, "legacy"))
    assert unscoped["units"] == 20
    assert await count(engine, t.jobs) <= 21


async def test_seed_fanout_covers_all_units_of_catalog_feature(engine, clock):
    await put_specs(engine, "breakfast")
    for i in range(23):
        await put_hotel(engine, f"Hotel {i}")
    app = make_app(engine, FakeMcp(), clock)
    payload = {"feature_code": "breakfast", "all_units": True}  # так ставит seed_all: признак каталога — для всех

    seeded = await handle_fan_out(app.ctx, Job(1, "fan_out", payload, "seed"))

    assert seeded["units"] == 23 and seeded["collect_jobs"] == 23


async def test_new_feature_only_collects_relevant_hotels_and_reuses_scope(engine, clock):
    first, _ = await put_hotel(engine)
    await put_hotel(engine, "Other hotel")
    app = make_app(engine, FakeMcp(), clock)
    job = Job(1, "new_feature", {"text": "рядом зарядка для электромобиля", "hotel_ids": [first]}, "nf")
    result = await handle_new_feature(app.ctx, job)
    await drain(app)
    assert result["feature_code"] == "ev_charging_nearby"
    assert await count(engine, t.feature_values) == 1
    again = await handle_new_feature(app.ctx, replace(job, key="nf2"))
    assert again["reused"] is True
    assert await count(engine, t.jobs, t.jobs.c.kind == "collect") == 1


async def test_verification_ignores_legacy_string_and_simulator_observations(engine, clock):
    await put_specs(engine, "breakfast")
    _, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    obs = NewObs(units["hotel"], "breakfast", "Да, есть.", "hotelier", "v1", "hotelier", 0.95, clock.now(), "legacy")
    async with app.ctx.uow() as repo:
        await repo.insert_observation(obs)
        await repo.insert_observation(
            replace(obs, value=True, idempotency_key="sim", evidence={"answered_by": "simulator"})
        )
    job = Job(1, "verify", {"unit_id": units["hotel"], "feature_code": "breakfast"}, "v")
    assert (await handle_verify(app.ctx, job))["status"] == "unknown"
    assert (await value_row(engine, units["hotel"], "breakfast")).value is None
    assert await count(engine, t.observations) == 2


async def test_simulated_evidence_does_not_become_real_through_composite(engine, clock):
    from sqlalchemy import select

    await put_specs(engine, "breakfast")
    _, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)
    obs = NewObs(
        units["hotel"],
        "breakfast",
        True,
        "hotelier",
        "v1",
        "hotelier",
        0.95,
        clock.now(),
        "sim-parent",
        evidence={"answered_by": "simulator"},
    )
    async with app.ctx.uow() as repo:
        await repo.insert_observation(obs)
    async with engine.connect() as conn:
        parent = (await conn.execute(select(t.observations.c.id))).scalar_one()
    async with app.ctx.uow() as repo:
        await repo.insert_observation(
            replace(
                obs,
                idempotency_key="derived",
                source="rules_composite",
                method="composite",
                evidence={"claims": [{"observation_id": str(parent)}]},
            )
        )
    job = Job(1, "verify", {"unit_id": units["hotel"], "feature_code": "breakfast"}, "v")
    assert (await handle_verify(app.ctx, job))["status"] == "unknown"
    assert await count(engine, t.observations) == 2
