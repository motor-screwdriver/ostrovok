import pytest
from conftest import put_hotel, put_specs
from fakes import FakeMcp, env
from helpers import count, days, drain, jobs_of, make_app, value_row
from odin_common.db import tables as t

from odin_agents.application.orchestrator import run_refresh, seed_all
from odin_agents.application.ports import ToolError
from odin_agents.infrastructure.repo import PgRepo

VIEW = env({"visible": True, "share": 0.12, "from_floor": 4}, source="dsm_view")
AIR = {"index": 30, "category": "good"}


async def setup_sea(engine, mcp):
    await put_specs(engine, "sea_view")
    hotel, units = await put_hotel(engine)
    return hotel, units


async def test_fan_out_collect_verify_writes_known_value_with_details_and_history(engine, clock) -> None:
    mcp = FakeMcp({"view.visibility": VIEW})
    hotel, units = await setup_sea(engine, mcp)
    app = make_app(engine, mcp, clock)
    assert await seed_all(app.ctx) == 1

    await drain(app)

    v = await value_row(engine, units["W"], "sea_view")
    assert (v.value, v.status, v.version, v.details) == (
        True,
        "known",
        1,
        {"share": 0.12, "from_floor": 4, "verification_status": "independently_verified"},
    )
    assert v.confidence == pytest.approx(0.85 * 0.9)  # надёжность dsm_view × качество geo_compute
    assert await count(engine, t.feature_value_history) == 1
    assert await count(engine, t.observations) == 1
    assert await value_row(engine, units["hotel"], "sea_view") is None  # признак фасадный, юнит отеля не трогаем


async def test_seed_twice_creates_no_duplicate_jobs(engine, clock) -> None:
    await setup_sea(engine, FakeMcp())
    app = make_app(engine, FakeMcp(), clock)

    assert (await seed_all(app.ctx), await seed_all(app.ctx)) == (1, 0)


async def test_same_collect_job_twice_gives_one_observation(engine, clock) -> None:
    mcp = FakeMcp({"view.visibility": VIEW})
    _, units = await setup_sea(engine, mcp)
    app = make_app(engine, mcp, clock)
    payload = {"unit_id": units["W"], "feature_code": "sea_view", "spec_version": 1}
    async with app.ctx.uow() as repo:
        await repo.enqueue("collect", payload, "k1")
    await drain(app)
    async with engine.begin() as conn:  # та же задача пришла повторно (ключ наблюдения тот же)
        await conn.execute(t.jobs.update().values(status="queued"))
    await drain(app)

    assert await count(engine, t.observations) == 1


async def test_collect_failing_midway_leaves_no_partial_observations(engine, clock, monkeypatch) -> None:
    await put_specs(engine, "air_quality")
    _, units = await put_hotel(engine)
    mcp = FakeMcp({"env.air_quality": env(AIR, source="xvpca", method="official_dataset")})
    app = make_app(engine, mcp, clock)
    real, calls = PgRepo.insert_observation, []

    async def flaky(self, obs):
        calls.append(obs.idempotency_key)
        if len(calls) == 2:
            raise RuntimeError("диск отвалился")
        return await real(self, obs)

    monkeypatch.setattr(PgRepo, "insert_observation", flaky)
    async with app.ctx.uow() as repo:
        await repo.enqueue(
            "collect", {"unit_id": units["hotel"], "feature_code": "air_quality", "spec_version": 1}, "c1"
        )

    await drain(app, limit=1)

    assert await count(engine, t.observations) == 0  # первое наблюдение откатилось вместе со вторым
    (job,) = await jobs_of(engine, "collect")
    assert (job.status, job.attempts) == ("queued", 1)


async def test_tool_unavailable_retries_then_on_last_attempt_value_stays_unknown(engine, clock) -> None:
    mcp = FakeMcp({"view.visibility": ToolError("source_unavailable", "503")})
    _, units = await setup_sea(engine, mcp)
    app = make_app(engine, mcp, clock, max_attempts=2)
    async with app.ctx.uow() as repo:
        await repo.enqueue("collect", {"unit_id": units["W"], "feature_code": "sea_view", "spec_version": 1}, "c1")
    await drain(app, limit=1)
    (job,) = await jobs_of(engine, "collect")
    assert (job.status, job.attempts, await count(engine, t.observations)) == ("queued", 1, 0)

    async with engine.begin() as conn:
        await conn.execute(t.jobs.update().values(run_after=t.jobs.c.created_at))
    await drain(app)

    v = await value_row(engine, units["W"], "sea_view")
    assert (v.status, v.value, await count(engine, t.observations)) == ("unknown", None, 0)


async def test_refresh_marks_expired_stale_and_requeues_collect_ttl_zero_untouched(engine, clock) -> None:
    mcp = FakeMcp({"view.visibility": VIEW, "env.air_quality": env(AIR, source="xvpca", method="official_dataset")})
    specs = await put_specs(engine, "sea_view", "air_quality")
    _, units = await put_hotel(engine)
    app = make_app(engine, mcp, clock)
    await seed_all(app.ctx)
    await drain(app)
    async with engine.begin() as conn:  # один признак «вечный»: ttl_days=0 → next_check_at пуст и не устаревает
        await conn.execute(
            t.feature_values.update().where(t.feature_values.c.feature_code == "air_quality").values(next_check_at=None)
        )
    clock.advance(days(specs["sea_view"].ttl_days + 1))

    res = await run_refresh(app.ctx)

    assert (res["stale"], res["jobs"]) == (1, 1)
    v = await value_row(engine, units["W"], "sea_view")
    assert (v.status, v.version) == ("stale", 2)
    assert (await value_row(engine, units["hotel"], "air_quality")).status == "known"
    assert await count(engine, t.feature_value_history, t.feature_value_history.c.status == "stale") == 1
    refresh_job = (await jobs_of(engine, "collect"))[-1]
    assert refresh_job.payload["refresh"].startswith("r")
    again = await run_refresh(app.ctx)
    assert (again["stale"], again["jobs"]) == (0, 0)  # попытка только что была: backoff, без дублей
    assert (await value_row(engine, units["W"], "sea_view")).version == 2  # и повторно не «устаревает»

    await drain(app)

    assert (await value_row(engine, units["W"], "sea_view")).status == "known"


async def test_new_source_version_requeues_collect(engine, clock) -> None:
    mcp = FakeMcp({"view.visibility": VIEW})
    _, units = await setup_sea(engine, mcp)
    app = make_app(engine, mcp, clock)
    await seed_all(app.ctx)
    await drain(app)
    async with engine.begin() as conn:
        await conn.execute(t.source_versions.insert().values(source="dsm_view", version="v2"))

    res = await run_refresh(app.ctx)

    assert (res["outdated_source"], res["jobs"]) == (1, 1)


async def test_unknown_is_rechecked_not_made_stale_and_collected_again(engine, clock) -> None:
    mcp = FakeMcp({"view.visibility": ToolError("out_of_region", "вне Барселоны")})
    _, units = await setup_sea(engine, mcp)
    app = make_app(engine, mcp, clock)
    await seed_all(app.ctx)
    await drain(app)
    v = await value_row(engine, units["W"], "sea_view")
    assert (v.status, v.next_check_at is not None) == ("unknown", True)
    assert (await run_refresh(app.ctx))["unknown"] == 0  # рано

    clock.advance(days(8))
    mcp.answers["view.visibility"] = VIEW  # источник восстановился
    res = await run_refresh(app.ctx)

    assert (res["stale"], res["unknown"], res["jobs"]) == (0, 1, 1)
    assert (await value_row(engine, units["W"], "sea_view")).status == "unknown"  # не stale
    await drain(app)
    assert (await value_row(engine, units["W"], "sea_view")).status == "known"


async def test_refresh_backs_off_when_source_stays_dead(engine, clock) -> None:
    mcp = FakeMcp({"view.visibility": [VIEW]})
    specs = await put_specs(engine, "sea_view")
    await put_hotel(engine)
    app = make_app(engine, mcp, clock)
    await seed_all(app.ctx)
    await drain(app)
    mcp.answers["view.visibility"] = ToolError("source_unavailable", "источник лёг")
    clock.advance(days(specs["sea_view"].ttl_days + 1))

    attempts = []
    for hours in (0, 1, 2, 5, 6, 7):  # паузы после неудач: 1 ч, 6 ч, 24 ч…
        clock.advance(days(hours / 24))
        attempts.append((await run_refresh(app.ctx))["jobs"])
        await drain(app)

    assert attempts == [1, 0, 0, 0, 0, 0]  # активный retry объединяет новые refresh
