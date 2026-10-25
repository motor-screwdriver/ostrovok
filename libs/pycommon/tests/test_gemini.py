"""Structured outputs Gemini: endpoint, схемы, валидация и ограниченные повторы без сети."""

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from pydantic import BaseModel, ConfigDict

from odin_common.catalog import FeatureSpec, load_catalog
from odin_common.clock import FixedClock
from odin_common.llm import GeminiLLM, LLMRequest, LLMUnavailable
from odin_common.llm.gateway import Cassette, RecordingLLM, ReplayLLM, build_llm
from odin_common.llm.gemini_options import GEMINI_MODEL, GeminiOptions
from odin_common.llm.types import LLMDeferred


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: str
    observe: bool


REQ = LLMRequest(
    "enrich_step",
    "smart",
    "Выбери действие в JSON.",
    "Заверши исследование.",
    Decision.model_json_schema(),
    max_tokens=100,
)
MODELS = {"smart": GEMINI_MODEL, "fast": GEMINI_MODEL}


def response(data=None, **kwargs):
    body = {
        "choices": [
            {
                "finish_reason": "stop",
                "message": {
                    "content": json.dumps(data if data is not None else {"action": "finish", "observe": False})
                },
            }
        ],
        "usage": {"prompt_tokens": 30, "completion_tokens": 15},
    }
    return httpx.Response(200, json=body, **kwargs)


@pytest.mark.parametrize("purpose", ["enrich_step", "plan", "extract", "feature_author", "hotelier_parse"])
async def test_collection_tasks_always_use_json_schema_not_prompt_only(purpose):
    def http(request):
        assert str(request.url) == "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        assert request.headers["authorization"] == "Bearer fixture-key"
        payload = json.loads(request.content)
        assert payload["model"] == GEMINI_MODEL
        assert payload["response_format"] == {
            "type": "json_schema",
            "json_schema": {"name": "odin_response", "strict": True, "schema": REQ.schema},
        }
        assert "tools" not in payload and "tool_choice" not in payload
        return response()

    client = GeminiLLM("fixture-key", MODELS, transport=httpx.MockTransport(http))
    result = await client.complete_json(replace(REQ, purpose=purpose))
    assert Decision.model_validate(result.data).observe is False
    assert result.model == GEMINI_MODEL and result.meta["provider"] == "gemini"


async def test_feature_spec_schema_is_sent_in_response_format_and_validated_with_pydantic():
    root = Path(__file__).resolve().parents[3]
    spec = next(s for s in load_catalog(root / "catalog/features") if s.code == "breakfast")
    req = replace(REQ, purpose="feature_author", schema=FeatureSpec.model_json_schema())

    def http(request):
        payload = json.loads(request.content)
        assert payload["response_format"]["type"] == "json_schema"
        assert payload["response_format"]["json_schema"]["schema"] == req.schema
        return response(spec.model_dump(mode="json"))

    result = await GeminiLLM("fixture-key", MODELS, transport=httpx.MockTransport(http)).complete_json(req)
    assert FeatureSpec.model_validate(result.data) == spec


@pytest.mark.parametrize(
    "content",
    ["not JSON", "[]", '{"action":"finish","observe":"yes"}', '{"action":"finish","observe":false,"invented":true}'],
)
async def test_bad_json_and_wrong_types_are_rejected_without_json_object_retry(content):
    calls = []

    def http(request):
        calls.append(request)
        body = response().json()
        body["choices"][0]["message"]["content"] = content
        return httpx.Response(200, json=body)

    with pytest.raises(LLMUnavailable):
        await GeminiLLM("fixture-key", MODELS, transport=httpx.MockTransport(http)).complete_json(REQ)
    assert len(calls) == 1


@pytest.mark.parametrize(
    ("header", "delay"), [(None, 60), ("0", 60), ("1", 60), ("120", 120), ("Thu, 01 Oct 2026 00:02:00 GMT", 120)]
)
async def test_429_has_no_inline_retry_and_preserves_retry_after(header, delay):
    calls = []

    def http(request):
        calls.append(request)
        return httpx.Response(429, headers={"Retry-After": header} if header is not None else {})

    clock = FixedClock(datetime(2026, 10, 1, tzinfo=UTC))
    client = GeminiLLM("fixture-key", MODELS, clock=clock, transport=httpx.MockTransport(http))
    with pytest.raises(LLMDeferred) as error:
        await client.complete_json(REQ)
    assert error.value.retry_after_s == delay
    with pytest.raises(LLMDeferred):
        await client.complete_json(REQ)
    assert len(calls) == 1
    clock.advance(timedelta(seconds=delay))
    with pytest.raises(LLMDeferred):
        await client.complete_json(REQ)
    assert len(calls) == 2


async def test_schema_rejection_does_not_downgrade_to_text_json():
    calls = []

    def http(request):
        calls.append(request)
        return httpx.Response(400)

    with pytest.raises(LLMUnavailable, match="400"):
        await GeminiLLM("fixture-key", MODELS, transport=httpx.MockTransport(http)).complete_json(REQ)
    assert len(calls) == 1


async def test_cache_and_record_replay_do_not_call_provider_twice(tmp_path):
    calls = []

    def http(request):
        calls.append(request)
        return response()

    live = GeminiLLM("fixture-key", MODELS, transport=httpx.MockTransport(http))
    recorded = RecordingLLM(live, Cassette(tmp_path))
    await recorded.complete_json(REQ)
    assert (await recorded.complete_json(REQ)).meta["cache_hit"]
    assert (await ReplayLLM(Cassette(tmp_path)).complete_json(REQ)).from_cassette
    assert len(calls) == 1


def test_empty_key_uses_replay_and_unrequested_models_are_rejected(tmp_path):
    assert isinstance(build_llm("live", None, tmp_path, MODELS, provider="gemini"), ReplayLLM)
    with pytest.raises(ValueError, match=GEMINI_MODEL):
        GeminiLLM("fixture-key", {"fast": "gemini-expensive-other"})
    assert GeminiOptions().max_attempts == 1
