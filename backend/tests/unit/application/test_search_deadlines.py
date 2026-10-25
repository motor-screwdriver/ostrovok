"""Медленная модель/очередь не должны доводить поиск до 30-секундного таймаута UI."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest
from fakes import MemoryCache
from odin_common.llm import LLMRequest, LLMResult
from odin_common.llm.groq import GroqLLM
from odin_common.llm.groq_quota import GROQ_MODEL

from odin_api.application.explanation import Explainer
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.application.search import SearchService
from odin_api.domain.models import Candidate, UnitValue


async def hanging_provider(_: httpx.Request) -> httpx.Response:
    await asyncio.Event().wait()
    raise AssertionError("медленный провайдер должен быть отменён по deadline")


def provider() -> GroqLLM:
    return GroqLLM(
        "test-key", {"smart": GROQ_MODEL, "fast": GROQ_MODEL}, transport=httpx.MockTransport(hanging_provider)
    )


async def test_slow_qu_is_cancelled_and_returns_rules(catalog, districts):
    cancelled = asyncio.Event()

    class SlowLLM:
        async def complete_json(self, req: LLMRequest) -> LLMResult:
            try:
                await asyncio.Event().wait()
            finally:
                cancelled.set()
            raise AssertionError("unreachable")

    qu = QueryUnderstanding(SlowLLM(), MemoryCache(), "live", timeout_s=0.01)
    parsed, degraded = await asyncio.wait_for(qu.parse("тихая сторона", catalog, districts), timeout=1)
    assert parsed.parsed_by == "rules" and "llm" in degraded
    assert cancelled.is_set()


async def test_qu_deadline_includes_wait_for_provider_lock(catalog, districts):
    llm = provider()
    await llm.lock.acquire()
    try:
        qu = QueryUnderstanding(llm, MemoryCache(), "live", timeout_s=0.01)
        parsed, degraded = await asyncio.wait_for(qu.parse("тихая сторона", catalog, districts), timeout=1)
        assert parsed.parsed_by == "rules" and degraded == ["llm"]
        assert llm.runtime.daily == 0
    finally:
        llm.lock.release()


def search_service(llm):
    spec = {"title_ru": "Тихая сторона", "query": {"synonyms_ru": ["тихий"]}}
    value = UnitValue(
        "u1", "hotel", "отель", "quiet_side", True, confidence=0.9, status="known", observation_ids=("o1",)
    )
    store = SimpleNamespace(
        feature_specs=AsyncMock(return_value=[("quiet_side", spec)]),
        districts=AsyncMock(return_value=[]),
        candidates=AsyncMock(return_value=[Candidate("h1", "Отель", (value,))]),
        research_states=AsyncMock(return_value={}),
        observation_sources=AsyncMock(return_value={"o1": "hotelier"}),
        log_search=AsyncMock(return_value="q1"),
    )
    hotels = SimpleNamespace(summaries=AsyncMock(return_value={"h1": {"id": "h1", "name": "Отель"}}))
    catalog = SimpleNamespace(pending=AsyncMock(return_value=[]), research_missing=AsyncMock())
    qu = QueryUnderstanding(llm, MemoryCache(), "live", timeout_s=0.01)
    return SearchService(store, hotels, qu, Explainer(llm), catalog)


async def test_five_parallel_searches_return_results_when_provider_hangs(monkeypatch):
    monkeypatch.setattr("odin_api.application.search.EXPLAIN_TIMEOUT_S", 0.02)
    llm = provider()
    service = search_service(llm)
    searches = [service.search(f"тихая сторона {i}", 10, False) for i in range(5)]
    results = await asyncio.wait_for(asyncio.gather(*searches), timeout=1)
    assert len(results) == 5
    for result in results:
        assert result["results"] and result["parsed"]["parsed_by"] == "rules"
        assert result["results"][0]["explanation"]["generated_by"] == "template"
        assert "llm" in result["degraded"]
    assert not llm.lock.locked()


async def test_external_cancellation_is_not_swallowed(catalog, districts):
    qu = QueryUnderstanding(provider(), MemoryCache(), "live")
    task = asyncio.create_task(qu.parse("тихая сторона", catalog, districts))
    await asyncio.sleep(0)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
