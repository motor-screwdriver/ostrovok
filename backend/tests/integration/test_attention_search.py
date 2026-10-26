"""Предупреждения «Что стоит знать» в выдаче: известный дискомфорт виден без вопроса."""

import pytest
from helpers import H1, H3

pytestmark = pytest.mark.integration


async def search(client, query, **kw):
    r = await client.post("/api/v1/search", json={"query": query, **kw})
    assert r.status_code == 200, r.text
    return r.json()


async def test_search_attention_warns_about_known_discomfort_unasked(client):
    body = await search(client, "отель недалеко от моря")

    by_id = {r["hotel"]["id"]: r for r in body["results"] + body["needs_verification"]}
    # о дискомфорте не спрашивали, но заметные известные значения — в карточке
    assert by_id[H3]["attention"] == [
        {"feature_code": "construction_nearby", "title": "Стройка рядом"},
        {"feature_code": "tourist_crowd", "title": "Туристическая нагрузка квартала"},
    ]
    assert by_id[H1]["attention"] == []  # известная «низкая» толпа — не повод пугать
