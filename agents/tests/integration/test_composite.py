from conftest import put_hotel, put_specs
from fakes import FakeMcp, env
from helpers import days, drain, make_app, value_row
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.application.orchestrator import run_refresh, seed_all

PARTS = ("romantic_sunset_stay", "sunset_view", "sea_view", "quiet_side")


def answers(sea: bool = True) -> dict:
    return {
        "view.sun_events": env(
            {"visible": True, "months_visible": [5, 6], "from_floor": 3, "over_sea": True}, "astral+dsm_raster"
        ),
        "view.visibility": env({"visible": sea, "share": 0.1, "from_floor": 2}, "dsm_raster"),
        "noise.facade_noise": env({"db": 44, "quiet": True}, "bcn_noise_map", "official_dataset"),
        "noise.noise_proxy": env({"db_estimate": 46, "quiet": True}, "osm"),
    }


async def start(engine, clock, **kw):
    await put_specs(engine, *PARTS)
    _, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(answers(**kw)), clock)
    await seed_all(app.ctx)
    await drain(app)
    return units, app


async def test_composite_true_when_all_parts_hold_and_claims_reference_existing_observations(engine, clock) -> None:
    units, _ = await start(engine, clock)

    v = await value_row(engine, units["hotel"], "romantic_sunset_stay")

    assert (v.value, v.status) == (True, "known")
    assert 0 < v.confidence < 0.54  # качество правила (0.54) × уверенность частей (<1), а не константа
    async with engine.connect() as conn:
        obs = (
            await conn.execute(select(t.observations).where(t.observations.c.feature_code == "romantic_sunset_stay"))
        ).all()
        existing = {str(i) for i in (await conn.execute(select(t.observations.c.id))).scalars()}
    assert len(obs) >= 1
    claims = obs[-1].evidence["claims"]
    assert claims and all(c["observation_id"] in existing for c in claims)
    assert obs[-1].method == "composite"


async def test_composite_false_as_soon_as_one_part_fails(engine, clock) -> None:
    units, _ = await start(engine, clock, sea=False)

    assert (await value_row(engine, units["hotel"], "romantic_sunset_stay")).value is False


async def test_composite_refresh_recomputes_after_ttl(engine, clock) -> None:
    units, app = await start(engine, clock)
    clock.advance(days(31))  # ttl составного признака — 30 дней

    res = await run_refresh(app.ctx)
    stale = (await value_row(engine, units["hotel"], "romantic_sunset_stay")).status
    await drain(app)

    assert res["stale"] >= 1 and stale == "stale"
    assert (await value_row(engine, units["hotel"], "romantic_sunset_stay")).status == "known"
