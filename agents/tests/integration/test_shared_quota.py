"""Несколько независимых клиентов/реплик делят квоту через настоящую тестовую БД."""

import asyncio
import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
import structlog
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


async def test_llm_audit_records_caller_and_feeds_grafana_panels(engine):
    def http(request):
        if b"fail" in request.content:
            return httpx.Response(400, json={"error": {"message": "bad"}})
        usage = {"prompt_tokens": 1000, "completion_tokens": 100}
        choice = {"finish_reason": "stop", "message": {"content": "{}"}}
        return httpx.Response(200, json={"choices": [choice], "usage": usage})

    url = engine.url.render_as_string(hide_password=False)
    options = CloudRuOptions(shared_database_url=url, requests_per_day=50)
    llm = CloudRuLLM(
        "key", {"fast": CLOUDRU_MODEL}, options=options, clock=FixedClock(datetime.now(UTC)),
        transport=httpx.MockTransport(http),
    )  # fmt: skip
    req = LLMRequest("query_understanding", "fast", "", "тихий номер", {"type": "object"}, max_tokens=10)
    with structlog.contextvars.bound_contextvars(service="api", client_ip="203.0.113.7", route="/api/v1/search"):
        await llm.complete_json(req)
        await llm.complete_json(req)  # кэш: бесплатно, но видно в аудите
        with pytest.raises(LLMUnavailable):
            await llm.complete_json(replace(req, user="fail"))
    await asyncio.gather(*llm.audit.pending)

    dashboard = json.loads((Path(__file__).parents[3] / "infra/grafana/dashboards/llm-usage.json").read_text())
    async with engine.connect() as conn:
        value = {p["title"]: (await conn.execute(text(grafana_sql(p)))).mappings().all() for p in dashboard["panels"]}
    per_call = (1000 * 15.86 + 100 * 61) / 1_000_000
    assert float(value["Потрачено всего, ₽"][0]["round"]) == round(per_call, 2)
    assert value["Платных вызовов"][0]["count"] == 1 and value["Ошибки и отказы"][0]["count"] == 1
    assert value["Осталось вызовов в суточном лимите"][0]["left_24h"] == 48
    who = value["Кто тратит: клиенты"][0]
    assert (who["who"], who["calls"], who["paid"], who["routes"]) == ("203.0.113.7", 3, 1, "/api/v1/search")
    statuses = [r["status"] for r in value["Последние вызовы"]]
    assert sorted(statuses) == ["cache_hit", "ok", "unavailable"]
    assert {r["prompt"] for r in value["Последние вызовы"]} == {"тихий номер", "fail"}


def grafana_sql(panel: dict) -> str:
    """Макросы Grafana → обычный SQL: «последние сутки, все клиенты»."""
    sql = panel["targets"][0]["rawSql"]
    sql = sql.replace("$__timeGroupAlias(created_at, $__interval)", "date_trunc('minute', created_at) AS time")
    return sql.replace("$__timeFilter(created_at)", "created_at > now() - interval '1 day'").replace("$who", "'__all'")
