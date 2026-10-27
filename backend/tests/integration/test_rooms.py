"""Номера: форма отельера «номера по сторонам» и сводка «подходят номера …» в поиске и сравнении."""

import uuid

import pytest
from fixtures import _value, uid
from helpers import H1, H2
from odin_common.db.service_tables import jobs
from odin_common.db.tables import units
from sqlalchemy import select

pytestmark = pytest.mark.integration


async def test_rooms_form_lists_sides_by_azimuth(client):
    body = (await client.get(f"/api/v1/hotelier/{H1}/rooms")).json()

    assert [(s["facade_side"], s["rooms"], s["rooms_count"]) for s in body["sides"]] == [("E", None, 0), ("W", None, 0)]
    assert (await client.get(f"/api/v1/hotelier/{uuid.uuid4()}/rooms")).status_code == 404


async def test_rooms_form_enqueues_normalized_ranges_once(client, seeded):
    form = {"sides": [{"facade_side": "W", "rooms": "501-503; 601"}, {"facade_side": "E", "rooms": " "}]}

    first = await client.post(f"/api/v1/hotelier/{H1}/rooms", json=form)
    again = await client.post(f"/api/v1/hotelier/{H1}/rooms", json=form)

    assert first.status_code == 202 and first.json()["job_id"] == again.json()["job_id"]
    async with seeded.connect() as conn:
        job = (await conn.execute(select(jobs).where(jobs.c.kind == "rooms_form"))).one()
    assert job.payload == {"hotel_id": H1, "sides": [{"facade_side": "W", "rooms": "501–503, 601"}]}
    assert job.priority == 10


@pytest.mark.parametrize(
    ("hotel", "sides"),
    [
        (H1, [{"facade_side": "W", "rooms": "пятый этаж"}]),
        (H1, [{"facade_side": "W", "rooms": "101-1010"}]),  # 910 номеров на сторону
        (H2, [{"facade_side": "E", "rooms": "101-110"}]),  # у отеля нет восточного фасада
        (H1, [{"facade_side": "W", "rooms": ""}]),  # ни одной заполненной стороны
        (H1, [{"facade_side": "UP", "rooms": "101"}]),
    ],
)
async def test_rooms_form_rejects_bad_input(client, hotel, sides):
    assert (await client.post(f"/api/v1/hotelier/{hotel}/rooms", json={"sides": sides})).status_code == 422


async def _rooms(engine) -> None:
    """Номера западной стороны H1: 301 ниже этажа заката (с 5-го), 501 и 502 — с закатом."""
    async with engine.begin() as conn:
        for n in ("301", "501", "502"):
            floor = int(n[0])
            await conn.execute(units.insert().values(id=uid(f"h1.r{n}"), hotel_id=uid("h1"), level="room",
                                                     facade_side="W", floor_from=floor, floor_to=floor,
                                                     label=f"номер {n}"))  # fmt: skip
            await _value(conn, f"h1.r{n}", "sunset_view", n != "301", {"room_floor": floor}, 0.54, "known",
                         "rooms_facing")  # fmt: skip


async def test_search_and_compare_show_matching_rooms(client, seeded):
    await _rooms(seeded)

    body = (await client.post("/api/v1/search", json={"query": "с видом на закат"})).json()
    compare = (await client.get(f"/api/v1/compare?ids={H1},{H2}")).json()

    h1 = next(r for r in body["results"] if r["hotel"]["id"] == H1)
    assert h1["rooms"] == {"rooms": "501–502", "count": 2, "total": 3}
    assert next(m for m in h1["matches"] if m["feature_code"] == "sunset_view")["unit_label"].startswith("западный")
    row = next(r for r in compare["rows"] if r["feature_code"] == "sunset_view")
    assert (row["cells"][0]["rooms_total"], row["cells"][0]["rooms_positive"]) == (3, "501–502")
    assert "rooms_total" not in row["cells"][1]
