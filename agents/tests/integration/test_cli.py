import asyncio
from datetime import datetime, timedelta

import pytest
from conftest import put_hotel
from fakes import CATALOG, CONTRACTS, FakeMcp, env
from helpers import count, drain, make_app, value_row
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.interface.cli import main
from odin_agents.interface.health import start_health
from odin_agents.interface.worker import process, publish_depth
from odin_agents.metrics import JOBS_DEPTH


@pytest.fixture
def cli_env(monkeypatch, db_url):
    monkeypatch.setenv("DATABASE_URL", db_url)
    monkeypatch.setenv("CATALOG_DIR", str(CATALOG))
    monkeypatch.setenv("CONTRACTS_DIR", str(CONTRACTS))
    monkeypatch.setenv("HOTELIER_SIMULATOR", "0")
    monkeypatch.setenv("LLM_MODE", "replay")


def last(capsys) -> str:
    return capsys.readouterr().out.strip().splitlines()[-1]


async def test_cli_seed_syncs_catalog_and_enqueues_fan_out_per_feature_idempotently(engine, cli_env, capsys) -> None:
    await main(["seed"])
    first = last(capsys)
    await main(["seed"])
    second = last(capsys)

    n = await count(engine, t.features)
    assert n >= 40 and first == f"seed: fan_out={n}" and second == "seed: fan_out=0"


async def test_cli_refresh_with_clock_offset_marks_expired_stale_and_prints_counts(
    engine, cli_env, clock, capsys
) -> None:
    await main(["sync"])
    capsys.readouterr()
    _, units = await put_hotel(engine)
    mcp = FakeMcp({"view.visibility": env({"visible": True, "share": 0.1, "from_floor": 4}, source="dsm_raster")})
    app = make_app(engine, mcp, clock)
    async with app.ctx.uow() as repo:
        await repo.enqueue("collect", {"unit_id": units["W"], "feature_code": "sea_view", "spec_version": 1}, "c1")
    clock.at = datetime.now(clock.at.tzinfo)  # наблюдение «сегодня», как у реального воркера
    await drain(app)

    await main(["refresh", "--clock-offset-days", "0"])
    assert last(capsys) == "refresh: stale=0 jobs=0"
    await main(["refresh", "--clock-offset-days", "400"])

    assert last(capsys) == "refresh: stale=1 jobs=1"
    assert (await value_row(engine, units["W"], "sea_view")).status == "stale"


async def test_process_unknown_job_kind_goes_straight_to_dead_letter(engine, clock) -> None:
    app = make_app(engine, FakeMcp(), clock)
    async with app.ctx.uow() as repo:
        await repo.enqueue("telepathy", {}, "x")

    await drain(app)

    async with engine.connect() as conn:
        row = (await conn.execute(select(t.jobs))).one()
    assert (row.status, row.attempts) == ("dead", 1) and "неизвестный тип" in row.last_error


async def test_process_handler_exception_retries_with_error_text(engine, clock) -> None:
    app = make_app(engine, FakeMcp(), clock)
    async with app.ctx.uow() as repo:
        await repo.enqueue("verify", {"unit_id": "not-a-uuid", "feature_code": "x"}, "x")
    job = await app.queue.claim()

    outcome = await process(app, job)

    assert outcome == "retry"
    async with engine.connect() as conn:
        assert (await conn.execute(select(t.jobs.c.last_error))).scalar().startswith("ValueError")


async def test_health_and_metrics_endpoints(engine) -> None:
    server = await start_health(engine, 0)
    port = server.sockets[0].getsockname()[1]

    async def get(path: str) -> str:
        r, w = await asyncio.open_connection("127.0.0.1", port)
        w.write(f"GET {path} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
        await w.drain()
        data = (await r.read()).decode()
        w.close()
        return data

    publish_depth([("collect", "queued", 3)])
    health, metrics, missing = await get("/health"), await get("/metrics"), await get("/nope")
    server.close()

    assert health.startswith("HTTP/1.1 200") and '"status":"ok"' in health
    assert 'odin_jobs_depth{kind="collect",status="queued"} 3.0' in metrics
    assert missing.startswith("HTTP/1.1 404")
    publish_depth([])
    assert JOBS_DEPTH.labels("collect", "queued")._value.get() == 0  # пропавшие из выборки пары обнуляются


async def test_cli_reverify_all_refolds_every_value_with_new_rules(engine, cli_env, clock, capsys) -> None:
    await main(["sync"])
    _, units = await put_hotel(engine)
    mcp = FakeMcp({"view.visibility": env({"visible": True, "share": 0.1, "from_floor": 4}, source="dsm_raster")})
    app = make_app(engine, mcp, clock)
    async with app.ctx.uow() as repo:
        await repo.enqueue("collect", {"unit_id": units["W"], "feature_code": "sea_view", "spec_version": 1}, "c1")
    await drain(app)
    async with engine.begin() as conn:  # «старая» свёртка: значение испорчено
        await conn.execute(t.feature_values.update().values(has_conflict=True, status="conflict", confidence=0.1))
    capsys.readouterr()

    await main(["reverify-all"])
    printed = last(capsys)
    await drain(app)

    assert printed == f"reverify-all: verify={await count(engine, t.feature_values)}"
    v = await value_row(engine, units["W"], "sea_view")
    assert (v.status, v.has_conflict) == ("known", False)


async def test_cli_recollect_recollects_only_named_features(engine, cli_env, clock, capsys) -> None:
    await main(["sync"])
    _, units = await put_hotel(engine)
    mcp = FakeMcp({"view.visibility": env({"visible": False, "share": 0.0}, source="dsm_raster")})
    app = make_app(engine, mcp, clock)
    async with app.ctx.uow() as repo:
        await repo.enqueue("collect", {"unit_id": units["W"], "feature_code": "sea_view", "spec_version": 1}, "c1")
    await drain(app)
    mcp.answers["view.visibility"] = env({"visible": True, "share": 0.1, "from_floor": 4}, source="dsm_raster")
    clock.advance(timedelta(hours=1))  # новое наблюдение того же источника вытесняет старое
    capsys.readouterr()

    await main(["recollect", "sea_view", "no_such_feature"])
    printed = last(capsys)
    await drain(app)

    assert printed == "recollect: collect=1"
    assert (await value_row(engine, units["W"], "sea_view")).value is True
