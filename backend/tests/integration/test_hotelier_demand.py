"""Кабинет отельера: вопросы по спросу гостей и вход по ссылке с токеном."""

import pytest
from fixtures import uid
from helpers import H1, H4
from odin_common.db.service_tables import search_log

from odin_api.application.hotelier_access import HotelierAccess

pytestmark = pytest.mark.integration
Q_CONFLICT, Q_CLOSED = str(uid("q/conflict")), str(uid("q/closed"))


async def test_questions_ordered_by_guest_demand(client, seeded):
    parsed = {"must": [{"feature_code": "walk_to_beach"}], "nice": [], "_context": {"hotel_ids": [H4]}}
    async with seeded.begin() as conn:
        for _ in range(2):
            await conn.execute(search_log.insert().values(query="до пляжа", parsed=parsed, unmapped=[], result_count=1))

    body = (await client.get(f"/api/v1/hotelier/{H4}/questions")).json()

    assert [(q["id"], q["demand"]) for q in body] == [(Q_CLOSED, 2), (Q_CONFLICT, 0)]


async def test_hotelier_link_token_guards_the_cabinet(make_client, monkeypatch):
    monkeypatch.setenv("HOTELIER_TOKEN_SECRET", "s3cret")
    c = make_client()
    own = {"X-Hotelier-Token": HotelierAccess("s3cret").token(H4)}
    other = {"X-Hotelier-Token": HotelierAccess("s3cret").token(H1)}

    denied = await c.get(f"/api/v1/hotelier/{H4}/passport")
    assert denied.status_code == 403 and denied.json()["error"]["code"] == "forbidden"
    assert (await c.get(f"/api/v1/hotelier/{H4}/questions", headers=own)).status_code == 200
    assert (await c.get(f"/api/v1/hotelier/questions/{Q_CONFLICT}", headers=other)).status_code == 403
    assert (await c.post(f"/api/v1/hotelier/questions/{Q_CONFLICT}/answer", json={"text": "да"})).status_code == 403
    assert (await c.get(f"/api/v1/hotelier/questions/{Q_CONFLICT}", headers=own)).status_code == 200
