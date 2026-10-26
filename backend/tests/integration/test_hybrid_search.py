"""Рабочий HTTP-поиск по фактам при недоступных LLM и Redis."""

import pytest
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

pytestmark = pytest.mark.integration


async def test_known_conditions_need_neither_llm_nor_redis(make_client):
    llm = FakeLLM({"query_understanding": LLMUnavailable("quota"), "explanation": LLMUnavailable("quota")})
    client = make_client(llm=llm, llm_mode="live", redis_url="redis://127.0.0.1:1/0")
    response = await client.post(
        "/api/v1/search",
        json={
            "query": "тихая сторона, с теневой стороной вечером",
            "create_missing_features": False,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["degraded"] == ["redis", "llm"] and body["parsed"]["parsed_by"] == "rules"
    assert body["parsed"]["unmapped"] == ["с теневой стороной вечером"]
    assert "Пока не проверено" in body["results"][0]["explanation"]["text"]
    assert len(llm.requests) == 1
