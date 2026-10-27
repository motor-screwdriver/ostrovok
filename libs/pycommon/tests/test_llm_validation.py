"""Локальная схема проверяется независимо от провайдера и кассеты."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from odin_common.catalog import FeatureSpec
from odin_common.llm.gateway import AnthropicLLM, Cassette, RecordingLLM, ReplayLLM, build_llm
from odin_common.llm.runtime import FREE_MODEL, OpenRouterOptions, retry_seconds
from odin_common.llm.types import LLMRequest, LLMResult, LLMUnavailable
from odin_common.llm.validation import parse_json
from odin_common.settings import CommonSettings

SCHEMA = {"type": "object", "required": ["ok"], "properties": {"ok": {"type": "boolean"}}}
REQ = LLMRequest("test", "fast", "system", "user", SCHEMA)


async def test_corrupt_or_schema_invalid_replay(tmp_path: Path) -> None:
    cassette = Cassette(tmp_path)
    cassette.save(REQ, LLMResult({"ok": "yes"}, "test"))
    with pytest.raises(LLMUnavailable, match="Schema"):
        await ReplayLLM(cassette).complete_json(REQ)
    cassette.path(REQ).write_text("invalid json")
    with pytest.raises(LLMUnavailable, match="кассета"):
        await ReplayLLM(cassette).complete_json(REQ)


async def test_schema_changes_revalidate_legacy_replay_key(tmp_path: Path) -> None:
    req = replace(REQ, replay_key="same")
    cassette = Cassette(tmp_path)
    cassette.save(req, LLMResult({"ok": True}, "test"))
    different = replace(req, schema={"type": "object", "required": ["missing"]})
    with pytest.raises(LLMUnavailable):
        await ReplayLLM(cassette).complete_json(different)


async def test_invalid_recording_never_written(tmp_path: Path) -> None:
    class Inner:
        async def complete_json(self, req: LLMRequest) -> LLMResult:
            return LLMResult({"ok": "wrong type"}, "test")

    cassette = Cassette(tmp_path)
    with pytest.raises(LLMUnavailable):
        await RecordingLLM(Inner(), cassette).complete_json(REQ)
    assert not cassette.path(REQ).exists()


@pytest.mark.parametrize("text", ["{", "[]", '{"ok":NaN}', '{"ok":123}'])
async def test_anthropic_invalid_json_uses_same_fallback_error(text: str) -> None:
    async def create(**_: object) -> SimpleNamespace:
        return SimpleNamespace(
            stop_reason="end_turn",
            content=[SimpleNamespace(type="text", text=text)],
            usage=SimpleNamespace(input_tokens=1, output_tokens=1),
        )

    llm = AnthropicLLM.__new__(AnthropicLLM)
    llm._client = SimpleNamespace(messages=SimpleNamespace(create=create))
    llm._errors = ()
    llm.models = {"smart": "test", "fast": "test"}
    with pytest.raises(LLMUnavailable):
        await llm.complete_json(REQ)


def test_pydantic_generated_schema_is_validated() -> None:
    with pytest.raises(LLMUnavailable):
        parse_json(json.dumps({"code": "invalid"}), FeatureSpec.model_json_schema())


def test_env_selects_openrouter_without_anthropic_key(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODE", "record")
    monkeypatch.setenv("LLM_MODEL_SMART", FREE_MODEL)
    monkeypatch.setenv("LLM_MODEL_FAST", FREE_MODEL)
    monkeypatch.setenv("LLM_REQUESTS_PER_DAY", "3")
    settings = CommonSettings()
    llm = build_llm(
        settings.llm_mode,
        settings.llm_api_key,
        tmp_path,
        settings.models,
        provider=settings.llm_provider,
        options=settings.llm_options,
    )
    assert isinstance(llm.inner, RecordingLLM)  # снаружи — аудит
    assert settings.effective_llm_mode == "record"
    assert settings.llm_options.requests_per_day == 3


def test_missing_selected_key_replays_even_with_other_provider_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-other-key")
    settings = CommonSettings()
    assert settings.llm_api_key is None and settings.effective_llm_mode == "replay"
    assert isinstance(build_llm("live", None, Path("missing"), settings.models, provider="openrouter"), ReplayLLM)


@pytest.mark.parametrize("values", [{"requests_per_day": -1}, {"timeout_s": 0}, {"max_attempts": 4}])
def test_invalid_limits_rejected(values: dict[str, int]) -> None:
    with pytest.raises(ValueError):
        OpenRouterOptions(**values)


def test_retry_after_date() -> None:
    from datetime import UTC, datetime  # noqa: PLC0415

    now = datetime(2026, 10, 24, tzinfo=UTC)
    assert retry_seconds("Sat, 24 Oct 2026 00:01:00 GMT", now, 0) == 60
    assert retry_seconds("invalid", now, 1) == 2
