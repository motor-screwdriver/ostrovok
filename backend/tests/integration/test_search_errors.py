"""Поиск: некорректный ввод и недоступные зависимости."""

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"query": ""},
        {"query": "   "},
        {"query": "x" * 501},
        {"query": "тихо", "limit": 0},
        {"query": "тихо", "limit": 51},
        {"query": "тихо", "extra": 1},
        {"query": "тихо", "date_from": "2026-13-45"},
        {"query": "тихо", "date_from": "20260501"},
        {"query": "\x00"},
        {"query": 5},
    ],
)
async def test_search_invalid_request_is_422_error_object(client, payload):
    r = await client.post("/api/v1/search", json=payload)

    assert r.status_code == 422
    assert r.json()["error"]["code"] == "invalid_input" and r.json()["error"]["request_id"]


async def test_search_not_json_body_is_422(client):
    r = await client.post("/api/v1/search", content=b"{oops", headers={"content-type": "application/json"})

    assert r.status_code == 422 and r.json()["error"]["code"] == "invalid_input"


async def test_search_database_down_is_503_error_object(make_client):
    client = make_client(database_url="postgresql+asyncpg://odin:odin@127.0.0.1:1/odin")

    r = await client.post("/api/v1/search", json={"query": "тихо"})

    assert r.status_code == 503 and r.json()["error"]["code"] == "unavailable"
    assert "Traceback" not in r.text


async def test_locations_returns_districts_sorted(client):
    r = await client.get("/api/v1/locations")

    assert [(x["code"], x["kind"]) for x in r.json()] == [("d:01", "district"), ("d:06", "district")]


async def test_search_nul_characters_are_stripped_not_crashing(client):
    r = await client.post("/api/v1/search", json={"query": "ти\x00хий номер", "create_missing_features": False})

    assert r.status_code == 200 and r.json()["query"] == "тихий номер"


@pytest.mark.parametrize("query", ["какой-то ебаный отель", "тихо' OR 1=1 --"])
async def test_search_rejects_unsafe_text_without_echoing_it(client, query):
    r = await client.post("/api/v1/search", json={"query": query})

    body = r.json()
    assert r.status_code == 200 and body["query"] == "Недопустимый запрос"
    assert body["pending_features"][0]["status"] == "rejected"
