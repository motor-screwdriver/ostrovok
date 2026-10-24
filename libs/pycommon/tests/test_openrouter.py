"""Без сети: OpenAI-compatible payload, JSON, квоты и HTTP-деградация."""

import asyncio
import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx
import pytest

from odin_common.clock import FixedClock
from odin_common.llm import LLMRequest, LLMUnavailable, OpenRouterLLM
from odin_common.llm.runtime import FREE_MODEL, OpenRouterOptions


@pytest.fixture
def request_json() -> LLMRequest:
    return LLMRequest(
        "plan",
        "smart",
        "system",
        "user",
        {
            "type": "object",
            "required": ["ok"],
            "additionalProperties": False,
            "properties": {"ok": {"type": "boolean"}},
        },
    )


def response(content: Any = '{"ok":true}', finish: str = "stop") -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "choices": [{"finish_reason": finish, "message": {"content": content}}],
            "usage": {"prompt_tokens": 12, "completion_tokens": 4},
        },
    )


def client(handler: Any, **options: Any) -> OpenRouterLLM:
    return OpenRouterLLM(
        "test-key",
        {"smart": FREE_MODEL, "fast": FREE_MODEL},
        transport=httpx.MockTransport(handler),
        options=OpenRouterOptions(**options),
    )


async def test_payload_free_schema_and_cache(request_json: LLMRequest) -> None:
    calls = []

    def handler(req: httpx.Request) -> httpx.Response:
        payload = json.loads(req.content)
        assert str(req.url) == "https://openrouter.ai/api/v1/chat/completions"
        assert payload["model"] == FREE_MODEL
        assert payload["response_format"]["json_schema"]["schema"] == request_json.schema
        assert "reasoning" not in payload
        assert payload["provider"] == {"require_parameters": True, "max_price": {"prompt": 0, "completion": 0}}
        assert "models" not in payload
        calls.append(req)
        return response()

    llm = client(handler, requests_per_day=1)
    first = await llm.complete_json(request_json)
    first.data["ok"] = False
    cached = await llm.complete_json(request_json)
    assert cached.data == {"ok": True} and cached.meta["cache_hit"]
    assert cached.input_tokens == cached.output_tokens == 0
    assert len(calls) == 1


@pytest.mark.parametrize(
    "content",
    [
        "not JSON",
        '```json\n{"ok":true}\n```',
        "[]",
        "null",
        '{"ok":"true"}',
        '{"ok":true,"extra":1}',
        "{}",
        '{"ok":NaN}',
    ],
)
async def test_invalid_json_or_schema_unavailable(request_json: LLMRequest, content: str) -> None:
    with pytest.raises(LLMUnavailable):
        await client(lambda _: response(content)).complete_json(request_json)


@pytest.mark.parametrize("finish", ["length", "content_filter", "error", "tool_calls"])
async def test_incomplete_response_unavailable(request_json: LLMRequest, finish: str) -> None:
    with pytest.raises(LLMUnavailable):
        await client(lambda _: response(finish=finish)).complete_json(request_json)


@pytest.mark.parametrize("body", [{}, {"choices": []}, {"error": {"code": 429}}, []])
async def test_malformed_envelope_unavailable(request_json: LLMRequest, body: Any) -> None:
    with pytest.raises(LLMUnavailable):
        await client(lambda _: httpx.Response(200, json=body)).complete_json(request_json)


async def test_network_failure_uses_existing_error(request_json: LLMRequest) -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("unavailable", request=req)

    with pytest.raises(LLMUnavailable, match="сеть"):
        await client(handler).complete_json(request_json)


@pytest.mark.parametrize("status", [400, 401, 402, 403])
async def test_non_retryable_status(request_json: LLMRequest, status: int) -> None:
    calls = []

    def handler(_: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(status)

    with pytest.raises(LLMUnavailable, match=str(status)):
        await client(handler).complete_json(request_json)
    assert calls == [1]


async def test_minute_day_limits_and_clock_reset(request_json: LLMRequest) -> None:
    llm = client(lambda _: response(), requests_per_minute=1, requests_per_day=2, cache_size=0)
    llm.runtime.clock = FixedClock(datetime(2026, 10, 24, tzinfo=UTC))
    await llm.complete_json(request_json)
    with pytest.raises(LLMUnavailable, match="лимит"):
        await llm.complete_json(request_json)
    llm.runtime.clock.advance(timedelta(seconds=60))
    await llm.complete_json(request_json)
    llm.runtime.clock.advance(timedelta(seconds=60))
    with pytest.raises(LLMUnavailable, match="лимит"):
        await llm.complete_json(request_json)
    llm.runtime.clock.advance(timedelta(days=1))
    await llm.complete_json(request_json)


@pytest.mark.parametrize("status", [429, 503])
async def test_retry_after_and_retry_success(request_json: LLMRequest, status: int) -> None:
    calls, waited = [], []
    clock = FixedClock(datetime(2026, 10, 24, tzinfo=UTC))

    def handler(_: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(status, headers={"Retry-After": "1"}) if len(calls) == 1 else response()

    async def sleep(seconds: float) -> None:
        waited.append(seconds)
        clock.advance(timedelta(seconds=seconds))

    llm = client(handler)
    llm.runtime.clock, llm.sleep = clock, sleep
    assert (await llm.complete_json(request_json)).data == {"ok": True}
    assert len(calls) == llm.runtime.daily == 2 and waited == [1]


async def test_long_retry_after_sets_cooldown_without_waiting(request_json: LLMRequest) -> None:
    calls = []

    def handler(_: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(429, headers={"Retry-After": "3600"})

    llm = client(handler)
    for _ in range(2):
        with pytest.raises(LLMUnavailable):
            await llm.complete_json(request_json)
    assert len(calls) == 1


async def test_retry_is_counted_against_daily_quota(request_json: LLMRequest) -> None:
    llm = client(lambda _: httpx.Response(429, headers={"Retry-After": "0"}), requests_per_day=1)
    with pytest.raises(LLMUnavailable, match="лимит"):
        await llm.complete_json(request_json)
    assert llm.runtime.daily == 1


async def test_retry_attempts_exhausted(request_json: LLMRequest) -> None:
    llm = client(lambda _: httpx.Response(429, headers={"Retry-After": "0"}))
    with pytest.raises(LLMUnavailable):
        await llm.complete_json(request_json)
    assert llm.runtime.daily == 2


async def test_cache_schema_prompt_model_ttl_and_eviction(request_json: LLMRequest) -> None:
    llm = client(lambda _: response(), cache_size=1, cache_ttl_s=5, requests_per_minute=20)
    clock = FixedClock(datetime(2026, 10, 24, tzinfo=UTC))
    llm.runtime.clock = clock
    await llm.complete_json(request_json)
    await llm.complete_json(replace(request_json, system="changed", replay_key="same"))
    await llm.complete_json(request_json)  # прежний запрос вытеснен
    clock.advance(timedelta(seconds=6))
    await llm.complete_json(request_json)  # TTL истёк
    await llm.complete_json(replace(request_json, schema={"type": "object"}))
    llm.models["smart"] = "nvidia/another:free"
    await llm.complete_json(request_json)
    assert llm.runtime.daily == 6


async def test_concurrent_identical_requests_share_result(request_json: LLMRequest) -> None:
    llm = client(lambda _: response())
    results = await asyncio.gather(*(llm.complete_json(request_json) for _ in range(4)))
    assert all(r.data == {"ok": True} for r in results)
    assert llm.runtime.daily == 1


@pytest.mark.parametrize("model", ["nvidia/paid", "openrouter/auto", "nvidia/m:free:nitro"])
def test_paid_or_implicit_routing_rejected(model: str) -> None:
    with pytest.raises(ValueError, match=":free"):
        OpenRouterLLM("test-key", {"smart": model, "fast": model})


async def test_free_router_records_actual_selected_model(request_json: LLMRequest) -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        body = json.loads(response().content)
        body["model"] = "nvidia/selected:free"
        return httpx.Response(200, json=body)

    result = await client(handler).complete_json(request_json)
    assert result.model == "nvidia/selected:free"


async def test_daily_free_quota_is_not_retried(request_json: LLMRequest) -> None:
    llm = client(lambda _: httpx.Response(429, json={"error": {"message": "free-models-per-day"}}))
    with pytest.raises(LLMUnavailable, match="дневной лимит"):
        await llm.complete_json(request_json)
    assert llm.runtime.daily == 1
