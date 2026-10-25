"""Отключение фолбэков обратимо и по умолчанию не мешает offline/replay."""

import pytest

from odin_common.llm import LLMUnavailable
from odin_common.llm.policy import fallback_enabled, require_fallback


def test_default_allows_offline_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LLM_FALLBACK_ENABLED", raising=False)
    assert fallback_enabled()
    require_fallback("нет кассеты")


@pytest.mark.parametrize("value", ["0", "false", "off", "no"])
def test_strict_mode_raises(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", value)
    with pytest.raises(LLMUnavailable, match="фолбэк отключён"):
        require_fallback("HTTP 429")
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "1")
    require_fallback("HTTP 429")
