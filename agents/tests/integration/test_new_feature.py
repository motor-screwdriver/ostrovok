import pytest
from conftest import put_hotel, put_specs
from fakes import FakeMcp, env, spec_of
from helpers import count, drain, jobs_of, make_app, value_row
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.infrastructure.repo import PgRepo

NEAREST = env({"found": True, "distance_m": 120.0, "name": "Endesa X"}, source="osm")
# зарядка EV — city.ev_chargers (OSM + Open Charge Map в одном инструменте)
EV = env({"nearest_m": 120.0, "found_by": "osm", "name": "Endesa X", "count": 1}, source="osm")


async def submit(app, text: str, rid: str = "r1") -> dict:
    async with app.ctx.uow() as repo:
        await repo.enqueue("new_feature", {"request_id": rid, "text": text}, f"newfeat:{rid}", 10)
    await drain(app)
    return (await jobs_of(app.engine, "new_feature"))[-1].result


async def test_new_feature_from_lexicon_is_saved_experimental_and_computed_for_all_hotels(engine, clock) -> None:
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp({"geo.nearest": NEAREST, "city.ev_chargers": EV}), clock)

    result = await submit(app, "рядом зарядка для электромобиля")

    assert result["status"] == "computing" and result["feature_code"] == "ev_charging_nearby"
    assert result["reused"] is False
    async with engine.connect() as conn:
        f = (await conn.execute(select(t.features).where(t.features.c.code == "ev_charging_nearby"))).one()
    assert (f.created_by, f.status) == ("agent", "experimental")
    v = await value_row(engine, units["hotel"], "ev_charging_nearby")
    assert (v.value, v.status, v.details) == (120.0, "known", {"verification_status": "independently_verified"})


async def test_new_feature_duplicate_of_existing_is_reused_without_creating(engine, clock) -> None:
    await put_specs(engine, "sea_view")
    app = make_app(engine, FakeMcp(), clock)

    result = await submit(app, "хочу вид на море из окна")

    assert (result["status"], result["feature_code"], result["reused"]) == ("ready", "sea_view", True)
    assert await count(engine, t.features) == 1


async def test_new_feature_requested_twice_second_time_is_reused(engine, clock) -> None:
    await put_specs(engine, "sea_view")
    app = make_app(engine, FakeMcp({"geo.nearest": NEAREST}), clock)
    await submit(app, "аптека рядом", "r1")

    second = await submit(app, "нужна аптека", "r2")

    assert (second["status"], second["feature_code"], second["reused"]) == ("ready", "pharmacy_nearby", True)


@pytest.mark.parametrize("text", ["отель недалеко", "ab"])
async def test_new_feature_unknown_phrase_rejected_with_reason_in_russian(engine, clock, text) -> None:
    app = make_app(engine, FakeMcp(), clock)

    result = await submit(app, text)

    assert result["status"] == "rejected" and result["feature_code"] is None
    assert any("а" <= ch <= "я" for ch in result["reason"].lower())
    assert await count(engine, t.features) == 0


async def test_sync_feature_inserts_new_updates_changed_bumps_version_and_keeps_agent_features(engine) -> None:
    sea = spec_of("sea_view")
    async with engine.begin() as conn:
        repo = PgRepo(conn)
        assert await repo.sync_feature(sea) is True
        assert await repo.sync_feature(sea) is False  # без изменений
        assert await repo.sync_feature(sea.model_copy(update={"ttl_days": 10})) is True
        await repo.save_plan("sea_view", 2, [{"tool": "x"}])
        cur = await repo.get_spec("sea_view")
        assert (cur.version, cur.ttl_days) == (2, 10)
        assert await repo.get_plan("sea_view", 1) is None  # план от старой версии не используется
        agent = sea.model_copy(update={"code": "agent_one", "created_by": "agent", "status": "experimental"})
        assert await repo.sync_feature(agent) is True
        assert (
            await repo.sync_feature(agent.model_copy(update={"ttl_days": 1})) is False
        )  # агентский признак YAML не трогает


async def test_new_feature_unknown_phrase_without_llm_is_asked_from_hoteliers_honestly(engine, clock) -> None:
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    app = make_app(engine, FakeMcp(), clock)

    result = await submit(app, "место для йоги на крыше")

    assert result["status"] == "computing" and result["feature_code"].startswith("hq_")
    assert "только из ответов отельеров" in result["reason"]  # прогресс не обещает автоматический источник
    async with engine.connect() as conn:
        f = (await conn.execute(select(t.features).where(t.features.c.code == result["feature_code"]))).one()
    assert (f.created_by, f.status, f.spec["tool_hints"], f.spec["level"]) == ("agent", "experimental", [], "hotel")
    assert f.spec["ask_hotelier"]["template_ru"] == "Есть ли в отеле: место для йоги на крыше?"
    asked = await jobs_of(app.engine, "ask_hotelier")
    assert any(j.payload["feature_code"] == result["feature_code"] for j in asked)
    again = await submit(app, "Место для йоги на крыше", "r2")
    assert (again["status"], again["feature_code"], again["reused"]) == ("ready", result["feature_code"], True)
    assert units["hotel"]


async def test_new_feature_pharmacy_is_separate_from_night_pharmacy(engine, clock) -> None:
    from fakes import spec_of

    async with engine.begin() as conn:
        await PgRepo(conn).sync_feature(spec_of("night_pharmacy"))
    await put_hotel(engine)
    app = make_app(engine, FakeMcp({"geo.nearest": NEAREST}), clock)

    result = await submit(app, "рядом аптека")

    assert (result["status"], result["feature_code"], result["reused"]) == ("computing", "pharmacy_nearby", False)
