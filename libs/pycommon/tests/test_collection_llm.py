from pathlib import Path

import pytest

from odin_common.llm import GeminiLLM, GroqLLM
from odin_common.llm.collection import build_collection_llm, collection_settings
from odin_common.llm.gateway import ReplayLLM
from odin_common.llm.gemini_options import GEMINI_MODEL, GeminiOptions, input_token_bound
from odin_common.llm.groq_quota import GROQ_MODEL
from odin_common.llm.shared_quota import reserve_state
from odin_common.llm.types import LLMDeferred
from odin_common.settings import CommonSettings


def test_collection_uses_gemini_without_changing_search_settings(monkeypatch):
    monkeypatch.delenv("COLLECTION_LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_REQUESTS_PER_DAY", "300")
    monkeypatch.setenv("LLM_TOKENS_PER_MINUTE", "8000")
    monkeypatch.setenv("LLM_SHARED_QUOTA", "0")
    common = CommonSettings(
        llm_provider="groq",
        llm_mode="live",
        groq_api_key="groq-key",
        gemini_api_key="gemini-key",
        llm_model_smart=GROQ_MODEL,
        llm_model_fast=GROQ_MODEL,
    )
    selected = collection_settings(common)
    assert common.llm_provider == "groq" and common.models["smart"] == GROQ_MODEL
    assert selected.models == {"fast": GEMINI_MODEL, "smart": GEMINI_MODEL}
    options = selected.llm_options
    assert isinstance(options, GeminiOptions) and options.shared_database_url == common.database_url
    assert (options.requests_per_minute, options.input_tokens_per_minute, options.requests_per_day) == (10, 200000, 450)
    assert isinstance(build_collection_llm(common).inner, GeminiLLM)


def test_missing_gemini_key_does_not_silently_switch_to_groq(monkeypatch):
    monkeypatch.delenv("COLLECTION_LLM_PROVIDER", raising=False)
    common = CommonSettings(
        llm_mode="live", gemini_api_key=None, groq_api_key="available-groq", cassette_dir=Path("/none")
    )
    assert isinstance(build_collection_llm(common).inner, ReplayLLM)


def test_reserve_groq_is_chosen_explicitly(monkeypatch):
    monkeypatch.setenv("COLLECTION_LLM_PROVIDER", "groq")
    common = CommonSettings(llm_mode="live", groq_api_key="fixture-key", gemini_api_key="fixture-gemini")
    assert isinstance(build_collection_llm(common).inner, GroqLLM)


def test_input_tpm_does_not_charge_max_output_tokens():
    payload = {
        "messages": [{"role": "user", "content": "Привет"}],
        "response_format": {"type": "json_schema"},
        "max_tokens": 1,
    }
    assert input_token_bound(payload) == input_token_bound({**payload, "max_tokens": 100000})
    assert input_token_bound(payload) >= len("Привет".encode())


def test_gemini_input_quota_rpm_and_rpd_wait_until_window_releases():
    options = GeminiOptions(input_tokens_per_minute=100)
    state = reserve_state({}, options, 100, 70)
    with pytest.raises(LLMDeferred) as error:
        reserve_state(state, options, 110, 40)
    assert error.value.retry_after_s == 50
    assert reserve_state(state, options, 160, 40)["minute"] == [[160, 40]]
    state = {"minute": [[100, 1]] * 10, "day": [[100, 1]] * 450}
    with pytest.raises(LLMDeferred) as error:
        reserve_state(state, options, 110, 1)
    assert error.value.retry_after_s == 86390


@pytest.mark.parametrize(
    "kwargs",
    [{"requests_per_minute": 11}, {"requests_per_day": 451}, {"input_tokens_per_minute": 200001}, {"max_attempts": 2}],
)
def test_gemini_budget_cannot_exceed_requested_safety_caps(kwargs):
    with pytest.raises(ValueError):
        GeminiOptions(**kwargs)
