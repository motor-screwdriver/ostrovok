"""Несколько независимых клиентов/реплик делят квоту через настоящую тестовую БД."""

import asyncio
import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import httpx
from odin_common.clock import FixedClock
from odin_common.llm import CloudRuLLM, GroqLLM, LLMRequest, LLMUnavailable
from odin_common.llm.cloudru import CLOUDRU_MODEL, CloudRuOptions
from odin_common.llm.gemini import GeminiLLM
from odin_common.llm.gemini_options import GEMINI_MODEL, GeminiOptions, input_token_bound
from odin_common.llm.groq_quota import GROQ_MODEL, GroqOptions
from sqlalchemy import text


async def test_two_replicas_reserve_atomically_before_http(engine, clock):
    calls = []

    def http(request):
        calls.append(request)
        return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {"content": "{}"}}]})

    options = GroqOptions(shared_database_url=engine.url.render_as_string(hide_password=False), requests_per_minute=1)
    clients = [
        GroqLLM(
            "same-test-key", {"fast": GROQ_MODEL}, options=options, clock=clock, transport=httpx.MockTransport(http)
        )
        for _ in range(6)
    ]
    req = LLMRequest("test", "fast", "", "", {"type": "object"}, max_tokens=10)
    results = await asyncio.gather(
        *(c.complete_json(replace(req, user=str(i))) for i, c in enumerate(clients)), return_exceptions=True
    )
    assert len(calls) == 1
    assert sum(isinstance(r, LLMUnavailable) for r in results) == 5


async def test_provider_retry_after_blocks_other_replica(engine, clock):
    calls = []

    def http(request):
        calls.append(request)
        return httpx.Response(429, headers={"Retry-After": "120"})

    options = GroqOptions(shared_database_url=engine.url.render_as_string(hide_password=False))
    clients = [
        GroqLLM(
            "same-test-key", {"fast": GROQ_MODEL}, options=options, clock=clock, transport=httpx.MockTransport(http)
        )
        for _ in range(2)
    ]
    req = LLMRequest("test", "fast", "", "", {"type": "object"}, max_tokens=10)
    for client in clients:
        result = await asyncio.gather(client.complete_json(req), return_exceptions=True)
        assert isinstance(result[0], LLMUnavailable)
    assert len(calls) == 1


async def test_gemini_workers_share_project_budget_across_different_keys(engine, clock):
    calls = []

    def http(request):
        calls.append(request)
        return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {"content": "{}"}}]})

    options = GeminiOptions(shared_database_url=engine.url.render_as_string(hide_password=False), cache_size=0)
    clients = [
        GeminiLLM(
            f"worker-key-{i}", {"fast": GEMINI_MODEL}, options=options, clock=clock, transport=httpx.MockTransport(http)
        )
        for i in range(12)
    ]
    req = LLMRequest("test", "fast", "", "", {"type": "object"}, max_tokens=10)
    results = await asyncio.gather(*(c.complete_json(req) for c in clients), return_exceptions=True)
    assert len(calls) == 10 and sum(isinstance(r, LLMUnavailable) for r in results) == 2
    assert len({c.shared.key for c in clients}) == 1


async def test_gemini_input_tpm_is_atomic_and_does_not_count_output(engine, clock):
    calls = []
    req = LLMRequest("test", "fast", "", "", {"type": "object"}, max_tokens=4000)
    probe = GeminiLLM("fixture", {"fast": GEMINI_MODEL})
    bound = input_token_bound(probe.payload(req, GEMINI_MODEL))
    options = GeminiOptions(
        shared_database_url=engine.url.render_as_string(hide_password=False), input_tokens_per_minute=bound * 2
    )

    def http(request):
        calls.append(request)
        return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {"content": "{}"}}]})

    clients = [
        GeminiLLM(str(i), {"fast": GEMINI_MODEL}, options=options, clock=clock, transport=httpx.MockTransport(http))
        for i in range(4)
    ]
    results = await asyncio.gather(*(c.complete_json(req) for c in clients), return_exceptions=True)
    assert len(calls) == 2 and sum(isinstance(r, LLMUnavailable) for r in results) == 2


async def test_gemini_429_cooldown_is_seen_by_another_worker(engine, clock):
    calls = []

    def http(request):
        calls.append(request)
        return httpx.Response(429, headers={"Retry-After": "180"})

    options = GeminiOptions(shared_database_url=engine.url.render_as_string(hide_password=False))
    clients = [
        GeminiLLM(str(i), {"fast": GEMINI_MODEL}, options=options, clock=clock, transport=httpx.MockTransport(http))
        for i in range(2)
    ]
    req = LLMRequest("test", "fast", "", "", {"type": "object"}, max_tokens=10)
    for c in clients:
        result = await asyncio.gather(c.complete_json(req), return_exceptions=True)
        assert isinstance(result[0], LLMUnavailable) and result[0].retry_after_s == 180
    assert len(calls) == 1


async def test_cloudru_spend_ledger_feeds_grafana_budget_panels(engine):
    def http(request):
        usage = {"prompt_tokens": 1000, "completion_tokens": 100}
        return httpx.Response(
            200, json={"choices": [{"finish_reason": "stop", "message": {"content": "{}"}}], "usage": usage}
        )

    url = engine.url.render_as_string(hide_password=False)
    options = CloudRuOptions(shared_database_url=url, cache_size=0, budget_rub=10, requests_per_day=50)
    clients = [
        CloudRuLLM(
            "same-key",
            {"fast": CLOUDRU_MODEL},
            options=options,
            clock=FixedClock(datetime.now(UTC)),
            transport=httpx.MockTransport(http),
        )
        for _ in range(2)
    ]
    req = LLMRequest("test", "fast", "", "", {"type": "object"}, max_tokens=10)
    await asyncio.gather(*(c.complete_json(replace(req, user=str(i))) for i, c in enumerate(clients)))

    dashboard = json.loads((Path(__file__).parents[3] / "infra/grafana/dashboards/llm-budget.json").read_text())
    async with engine.connect() as conn:
        value = {p["title"]: (await conn.execute(text(p["targets"][0]["rawSql"]))).all() for p in dashboard["panels"]}
    per_call = (1000 * 15.86 + 100 * 61) / 1_000_000
    assert float(value["Потрачено, ₽"][0][0]) == round(2 * per_call, 2)
    assert float(value["Осталось на балансе, ₽"][0][0]) == round(10 - 2 * per_call, 2)
    assert value["Хватит ещё на вызовов"][0][0] == (10 - 2 * per_call) // per_call
    assert value["Осталось вызовов за 24 ч"][0][0] == 48
    assert value["Расход по провайдерам"][0][:2] == ("cloudru", 2)
