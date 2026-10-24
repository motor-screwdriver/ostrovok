"""Переключение на Gemma сохраняет строгую локальную схему и альтернативные модели."""

import json

import httpx
import pytest

from odin_common.catalog import FeatureSpec
from odin_common.llm import LLMRequest, LLMUnavailable, OpenRouterLLM
from odin_common.llm.runtime import FREE_MODEL, GEMMA_MODEL
from odin_common.settings import CommonSettings


def test_default_provider_and_both_tiers_are_free_router(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("LLM_PROVIDER", "LLM_MODEL_SMART", "LLM_MODEL_FAST"):
        monkeypatch.delenv(name, raising=False)
    settings = CommonSettings()
    assert settings.llm_provider == "openrouter"
    assert settings.models == {"smart": FREE_MODEL, "fast": FREE_MODEL}


def test_nemotron_retains_schema_mode() -> None:
    model = "nvidia/nemotron-3.5-super-vl:free"
    llm = OpenRouterLLM("test-key", {"smart": model, "fast": model})
    req = LLMRequest("test", "fast", "system", "user", {"type": "object"})
    payload = llm.payload(req, model)
    assert payload["response_format"]["json_schema"]["schema"] == req.schema
    assert "reasoning" not in payload


async def test_gemma_feature_schema_is_in_prompt_and_checked_locally() -> None:
    schema = FeatureSpec.model_json_schema()

    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert payload["model"] == GEMMA_MODEL
        assert payload["response_format"] == {"type": "json_object"}
        assert json.dumps(schema, ensure_ascii=False, separators=(",", ":")) in payload["messages"][0]["content"]
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": '{"code":"incomplete"}'},
                    }
                ]
            },
        )

    llm = OpenRouterLLM("test-key", {"smart": GEMMA_MODEL, "fast": GEMMA_MODEL}, transport=httpx.MockTransport(handler))
    with pytest.raises(LLMUnavailable, match="Schema"):
        await llm.complete_json(LLMRequest("feature_author", "smart", "system", "user", schema))
