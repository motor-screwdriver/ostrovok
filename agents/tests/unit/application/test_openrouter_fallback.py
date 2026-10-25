"""Общий OpenRouter gateway не меняет детерминированные пути агента."""

from datetime import UTC, datetime

import httpx
import pytest
from fakes import CONTRACTS, FakeMcp, make_ctx, spec_of
from odin_common.clock import FixedClock
from odin_common.llm.openrouter import OpenRouterLLM
from odin_common.llm.runtime import FREE_MODEL, OpenRouterOptions

from odin_agents.application.hotelier_text import parse_reply
from odin_agents.application.llm_call import Budget
from odin_agents.application.new_feature import author_spec
from odin_agents.application.plan import make_plan
from odin_agents.application.ports import Retry
from odin_agents.infrastructure.files import load_tools


def provider(quota: int) -> OpenRouterLLM:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": "not JSON"},
                    }
                ]
            },
        )

    return OpenRouterLLM(
        "test-key",
        {"smart": FREE_MODEL, "fast": FREE_MODEL},
        options=OpenRouterOptions(requests_per_day=quota),
        transport=httpx.MockTransport(handler),
    )


@pytest.mark.parametrize("quota", [5])
async def test_planner_falls_back_to_tool_hints(quota):
    spec = spec_of("sea_view")
    steps, by = await make_plan(spec, load_tools(CONTRACTS), provider(quota), Budget())
    assert by == "hints" and steps == list(spec.tool_hints)


async def test_hotelier_schema_failure_uses_rules():
    result = await parse_reply(
        provider(5), spec_of("pets_allowed"), "Можно с собакой?", "Да, принимаем собак до 10 кг, 15 € в сутки", Budget()
    )
    assert result["parser"] == "rules" and result["value"] is True
    assert result["details"]["max_weight_kg"] == 10


async def test_feature_generator_quota_defers_job_without_creating_spec():
    ctx = make_ctx(None, FakeMcp(), FixedClock(datetime(2026, 10, 24, tzinfo=UTC)))
    ctx.llm = provider(0)
    ctx.lexicon = []
    with pytest.raises(Retry):
        await author_spec(ctx, "с джакузи")


@pytest.mark.parametrize("quota", [5])
async def test_strict_planner_never_uses_hints(monkeypatch, quota):
    from odin_common.llm import LLMUnavailable

    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    with pytest.raises(LLMUnavailable, match="фолбэк отключён"):
        await make_plan(spec_of("sea_view"), load_tools(CONTRACTS), provider(quota), Budget())


async def test_strict_hotelier_never_uses_rules(monkeypatch):
    from odin_common.llm import LLMUnavailable

    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    with pytest.raises(LLMUnavailable, match="фолбэк отключён"):
        await parse_reply(provider(5), spec_of("pets_allowed"), "С собакой?", "Да", Budget())


async def test_planner_quota_defers_job_without_calling_provider():
    with pytest.raises(Retry):
        await make_plan(spec_of("sea_view"), load_tools(CONTRACTS), provider(0), Budget())
