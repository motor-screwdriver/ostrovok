"""Cloud.ru через HTTP-фейк: endpoint, модель, настройка GPT-OSS и выбор из настроек без сети."""

import json
from dataclasses import replace
from pathlib import Path

import httpx
import pytest

from odin_common.llm import CloudRuLLM, LLMRequest
from odin_common.llm.cloudru import CLOUDRU_MODEL, CloudRuOptions
from odin_common.llm.collection import build_collection_llm
from odin_common.llm.gateway import ReplayLLM, build_llm
from odin_common.settings import CommonSettings

REQ = LLMRequest(
    "query_understanding",
    "fast",
    "system",
    "user",
    {"type": "object", "additionalProperties": False, "required": ["ok"], "properties": {"ok": {"type": "boolean"}}},
)
MODELS = {"smart": CLOUDRU_MODEL, "fast": CLOUDRU_MODEL}


async def test_json_mode_payload_goes_to_cloudru_with_short_reasoning() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        assert str(req.url) == "https://foundation-models.api.cloud.ru/v1/chat/completions"
        assert req.headers["authorization"] == "Bearer test-key"
        body = json.loads(req.content)
        assert body["model"] == CLOUDRU_MODEL and body["reasoning_effort"] == "low"
        assert body["response_format"] == {"type": "json_object"} and '"ok"' in body["messages"][0]["content"]
        return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {"content": '{"ok":true}'}}]})

    llm = CloudRuLLM("test-key", MODELS, transport=httpx.MockTransport(handler))
    result = await llm.complete_json(REQ)
    assert result.data == {"ok": True} and result.meta["provider"] == "cloudru"


def test_only_russia_hosted_model_is_allowed() -> None:
    with pytest.raises(ValueError, match=r"Cloud\.ru"):
        CloudRuLLM("test-key", {"smart": "openai/gpt-oss-20b", "fast": CLOUDRU_MODEL})


def test_settings_pick_cloudru_key_model_and_budget_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("LLM_REQUESTS_PER_MINUTE", "LLM_REQUESTS_PER_DAY"):
        monkeypatch.delenv(name, raising=False)
    s = CommonSettings(
        llm_provider="cloudru", llm_mode="live", cloudru_api_key="k", llm_model_smart="", llm_model_fast=""
    )
    assert s.llm_api_key == "k" and s.models == MODELS
    assert s.llm_options == replace(CloudRuOptions(), shared_database_url=s.database_url)
    assert isinstance(build_llm(s.llm_mode, s.llm_api_key, Path("/none"), s.models, provider="cloudru"), CloudRuLLM)


def test_collection_uses_cloudru_when_chosen_and_replays_without_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COLLECTION_LLM_PROVIDER", "cloudru")
    monkeypatch.delenv("COLLECTION_LLM_MODEL_SMART", raising=False)
    monkeypatch.delenv("COLLECTION_LLM_MODEL_FAST", raising=False)
    assert isinstance(build_collection_llm(CommonSettings(llm_mode="live", cloudru_api_key="k")).inner, CloudRuLLM)
    keyless = CommonSettings(llm_mode="live", cloudru_api_key=None, cassette_dir=Path("/none"))
    assert isinstance(build_collection_llm(keyless).inner, ReplayLLM)
