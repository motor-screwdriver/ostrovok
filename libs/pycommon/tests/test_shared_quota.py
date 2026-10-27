import pytest

from odin_common.llm.groq_quota import GroqOptions
from odin_common.llm.shared_quota import reserve_state
from odin_common.llm.types import LLMDeferred


def test_token_budget_and_rolling_windows_do_not_reset_at_calendar_boundary():
    options = GroqOptions(tokens_per_minute=100, tokens_per_day=200)
    state = reserve_state({}, options, 86399, 80)
    with pytest.raises(LLMDeferred, match="токенов"):
        reserve_state(state, options, 86400, 30)
    state = reserve_state(state, options, 86460, 100)
    with pytest.raises(LLMDeferred, match="токенов"):
        reserve_state(state, options, 86530, 100)
    assert reserve_state(state, options, 172861, 100)["day"] == [[172861, 100]]


def test_shared_cooldown_is_monotonic_and_does_not_spend_request_quota():
    options = GroqOptions()
    state = reserve_state({}, options, 10, None, 120)
    state = reserve_state(state, options, 20, None, 1)
    assert state == {"minute": [], "day": [], "blocked_until": 130, "requests_per_day": options.requests_per_day}
    with pytest.raises(LLMDeferred):
        reserve_state(state, options, 129, 1)
    assert reserve_state(state, options, 130, 1)["minute"] == [[130, 1]]
