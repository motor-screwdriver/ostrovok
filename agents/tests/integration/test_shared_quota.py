"""Несколько независимых клиентов/реплик делят квоту через настоящую тестовую БД."""

import asyncio
from dataclasses import replace

import httpx
from odin_common.llm import GroqLLM, LLMRequest, LLMUnavailable
from odin_common.llm.gemini import GeminiLLM
from odin_common.llm.gemini_options import GEMINI_MODEL, GeminiOptions, input_token_bound
from odin_common.llm.groq_quota import GROQ_MODEL, GroqOptions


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
