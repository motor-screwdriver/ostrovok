"""Groq через HTTP-фейк: payload, JSON-схемы, квоты и ошибки без сети."""

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest

from odin_common.catalog import FeatureSpec
from odin_common.clock import FixedClock
from odin_common.llm import GroqLLM, LLMRequest, LLMUnavailable
from odin_common.llm.gateway import Cassette, RecordingLLM, ReplayLLM, build_llm
from odin_common.llm.groq_quota import GROQ_MODEL, GroqOptions
from odin_common.settings import CommonSettings

REQ = LLMRequest(
    "test",
    "fast",
    "system",
    "user",
    {
        "type": "object",
        "additionalProperties": False,
        "required": ["ok"],
        "properties": {"ok": {"type": "boolean"}},
    },
)
MODELS = {"smart": GROQ_MODEL, "fast": GROQ_MODEL}


def response(content: str = '{"ok":true}') -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "choices": [{"finish_reason": "stop", "message": {"content": content}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10},
        },
    )


def client(handler: Any, **limits: Any) -> GroqLLM:
    return GroqLLM("test-key", MODELS, options=GroqOptions(**limits), transport=httpx.MockTransport(handler))


async def test_strict_payload_and_output_cap() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        assert str(req.url) == "https://api.groq.com/openai/v1/chat/completions"
        assert req.headers["authorization"] == "Bearer test-key"
        body = json.loads(req.content)
        assert body["model"] == GROQ_MODEL and body["max_tokens"] == 1500
        assert body["response_format"]["json_schema"] == {"name": "odin_response", "strict": True, "schema": REQ.schema}
        assert "provider" not in body and "models" not in body
        return response()

    result = await client(handler).complete_json(REQ)
    assert result.data == {"ok": True} and result.meta["provider"] == "groq"


async def test_feature_schema_uses_json_mode_and_full_local_validation() -> None:
    req = replace(REQ, schema=FeatureSpec.model_json_schema(), purpose="feature_author")

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["response_format"] == {"type": "json_object"}
        assert "details_schema" in body["messages"][0]["content"]
        return response('{"code":"missing-required-fields"}')

    with pytest.raises(LLMUnavailable, match="Schema"):
        await client(handler).complete_json(req)


@pytest.mark.parametrize("value", ["not JSON", "[]", '{"ok":"yes"}', '{"ok":true,"extra":1}'])
async def test_invalid_content_is_unavailable(value: str) -> None:
    with pytest.raises(LLMUnavailable):
        await client(lambda _: response(value)).complete_json(REQ)


@pytest.mark.parametrize("model", ["groq/compound", "nvidia/model:free", "openai/gpt-oss-safeguard-20b"])
def test_only_selected_free_plan_models_allowed(model: str) -> None:
    with pytest.raises(ValueError, match="GPT-OSS"):
        GroqLLM("test-key", {"smart": model, "fast": model})


async def test_network_error_uses_fallback_error() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down", request=req)

    with pytest.raises(LLMUnavailable, match="сеть"):
        await client(handler).complete_json(REQ)


async def test_429_cooldown_and_attempts() -> None:
    calls = []

    def handler(_: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(429, headers={"Retry-After": "120"})

    llm = client(handler)
    for _ in range(2):
        with pytest.raises(LLMUnavailable):
            await llm.complete_json(REQ)
    assert calls == [1]


async def test_minute_token_limit_cache_and_reset() -> None:
    llm = client(lambda _: response(), tokens_per_minute=2000, max_output_tokens=500)
    clock = FixedClock(datetime(2026, 10, 24, tzinfo=UTC))
    llm.runtime.clock = clock
    await llm.complete_json(REQ)
    cached = await llm.complete_json(REQ)
    assert cached.meta["cache_hit"] and llm.runtime.daily == 1
    long = replace(REQ, user="x" * 8000)
    with pytest.raises(LLMUnavailable, match="токенов"):
        await llm.complete_json(long)
    assert llm.runtime.daily == 1  # не было HTTP-попытки
    clock.advance(timedelta(seconds=60))
    await llm.complete_json(replace(REQ, user="another"))
    assert llm.runtime.daily == 2


async def test_daily_token_limit_reset() -> None:
    llm = client(lambda _: response(), tokens_per_day=900, max_output_tokens=500, cache_size=0)
    clock = FixedClock(datetime(2026, 10, 24, tzinfo=UTC))
    llm.runtime.clock = clock
    await llm.complete_json(REQ)
    clock.advance(timedelta(seconds=60))
    with pytest.raises(LLMUnavailable, match="дневной"):
        await llm.complete_json(REQ)
    clock.advance(timedelta(days=1))
    await llm.complete_json(REQ)


async def test_request_quota_failure_does_not_consume_tokens() -> None:
    llm = client(lambda _: response(), requests_per_day=0)
    with pytest.raises(LLMUnavailable, match="запросов"):
        await llm.complete_json(REQ)
    assert llm.token_quota.daily == 0


async def test_usage_larger_than_estimate_increases_token_reservation() -> None:
    body = response().json()
    body["usage"] = {"prompt_tokens": 3500, "completion_tokens": 500}
    llm = client(lambda _: httpx.Response(200, json=body))
    await llm.complete_json(REQ)
    assert llm.token_quota.daily == 4000


async def test_record_replay_with_groq(tmp_path: Path) -> None:
    llm = client(lambda _: response())
    cassette = Cassette(tmp_path)
    await RecordingLLM(llm, cassette).complete_json(REQ)
    replay = await ReplayLLM(cassette).complete_json(REQ)
    assert replay.data == {"ok": True} and replay.model == GROQ_MODEL and replay.from_cassette


def test_settings_select_key_and_provider_defaults(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in ("LLM_MODEL_SMART", "LLM_MODEL_FAST", "LLM_REQUESTS_PER_DAY", "LLM_REQUESTS_PER_MINUTE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    settings = CommonSettings()
    assert settings.models == MODELS and settings.llm_api_key == "test-key"
    assert settings.llm_options.requests_per_day == 300
    assert isinstance(
        build_llm(
            "live",
            settings.llm_api_key,
            tmp_path,
            settings.models,
            provider=settings.llm_provider,
            options=settings.llm_options,
        ).inner,  # снаружи — аудит
        GroqLLM,
    )


def test_other_keys_do_not_activate_groq(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-other-key")
    settings = CommonSettings()
    assert settings.llm_api_key is None and settings.effective_llm_mode == "replay"
    assert isinstance(build_llm("live", None, tmp_path, settings.models, provider="groq"), ReplayLLM)
