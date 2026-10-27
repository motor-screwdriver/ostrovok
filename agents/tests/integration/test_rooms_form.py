"""Форма «номера по сторонам»: номера всех сторон разом, этаж из номера, вид фасада — только с нужного этажа."""

from dataclasses import replace

from conftest import put_hotel, put_specs
from fakes import FakeMcp
from helpers import drain, jobs_of, make_app, value_row
from odin_common.db import tables as t
from sqlalchemy import select

from odin_agents.application.collect_jobs import enqueue_verify
from odin_agents.application.ports import NewObs
from odin_agents.application.rooms_form import parse_rooms


def test_parse_rooms_ranges_and_garbage() -> None:
    assert parse_rooms("501-503, 601–602; 701") == (["501", "502", "503", "601", "602", "701"], "501–503, 601–602, 701")
    assert parse_rooms("пятый этаж") == ([], "") and parse_rooms("510-501") == ([], "")
    assert parse_rooms("101-1010") == ([], "")  # 910 номеров на сторону — опечатка


async def test_rooms_form_creates_rooms_with_floors_and_floor_aware_view(engine, clock) -> None:
    await put_specs(engine, "rooms_facing", "sea_view")
    hotel, units = await put_hotel(engine, facades=("W", "E"))
    app = make_app(engine, FakeMcp(), clock)
    sea = NewObs(units["W"], "sea_view", True, "dsm_view", "v1", "geo_compute", 0.8, clock.now(), "t:sea")
    async with app.ctx.uow() as repo:
        await repo.insert_observation(replace(sea, details={"from_floor": 5, "share": 0.3}))
        await enqueue_verify(repo, units["W"], "sea_view")
    await drain(app)  # вид фасада уже посчитан — форма приходит позже
    async with app.ctx.uow() as repo:
        sides = [{"facade_side": "W", "rooms": "301, 501-502"}, {"facade_side": "E", "rooms": ""}, {"facade_side": "X"}]
        await repo.enqueue("rooms_form", {"hotel_id": hotel, "sides": sides}, "rooms:test", 10)
    await drain(app)

    (job,) = await jobs_of(engine, "rooms_form")
    assert job.result["rooms_added"] == 3 and [s["facade_side"] for s in job.result["sides"]] == ["W"]
    async with engine.connect() as conn:
        rows = (await conn.execute(select(t.units).where(t.units.c.level == "room"))).all()
    by_label = {r.label: r for r in rows}
    assert (by_label["номер 301"].floor_from, by_label["номер 502"].floor_to, by_label["номер 301"].facade_side) == (
        3,
        5,
        "W",
    )
    low, high = (
        await value_row(engine, str(by_label["номер 301"].id), "sea_view"),
        await value_row(engine, str(by_label["номер 501"].id), "sea_view"),
    )
    assert (low.value, low.details["below_from_floor"]) == (False, True)
    assert (high.value, high.details["room_floor"]) == (True, 5)
    facade = await value_row(engine, units["W"], "rooms_facing")
    assert facade.value == "301, 501–502"
