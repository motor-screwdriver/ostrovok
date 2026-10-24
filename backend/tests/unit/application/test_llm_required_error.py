"""Отказ обязательной LLM отдаётся клиенту как 503 в формате API."""

import httpx
from fastapi import FastAPI
from odin_common.llm import LLMUnavailable

from odin_api.interface.errors import install


async def test_required_llm_failure_is_explicit_503():
    app = FastAPI()
    install(app)

    @app.get("/probe")
    async def probe():
        raise LLMUnavailable("HTTP 429")

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/probe")
    assert response.status_code == 503
    assert response.json()["error"] == {
        "code": "unavailable",
        "message": "LLM временно недоступна. Фолбэк отключён.",
    }


async def test_daily_quota_has_client_readable_reason():
    app = FastAPI()
    install(app)

    @app.get("/quota")
    async def quota():
        raise LLMUnavailable("OpenRouter: исчерпан дневной лимит бесплатных моделей")

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/quota")
    assert response.status_code == 503
    assert response.json()["error"]["details"] == {"reason": "llm_daily_limit"}
