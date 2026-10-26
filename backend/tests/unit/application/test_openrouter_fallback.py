"""Настоящий gateway с HTTP-фейком сохраняет QU/Explanation fallback."""

import httpx
import pytest
from fakes import MemoryCache
from odin_common.llm.openrouter import OpenRouterLLM
from odin_common.llm.runtime import FREE_MODEL, OpenRouterOptions

from odin_api.application.explanation import Explainer
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.domain.explain import Fact


def provider(status: int, content: str = "invalid", quota: int = 5) -> OpenRouterLLM:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": content},
                    }
                ]
            },
            headers={"Retry-After": "3600"},
        )

    return OpenRouterLLM(
        "test-key",
        {"smart": FREE_MODEL, "fast": FREE_MODEL},
        options=OpenRouterOptions(requests_per_day=quota),
        transport=httpx.MockTransport(handler),
    )


@pytest.mark.parametrize(("status", "quota"), [(200, 5), (503, 5), (429, 5), (200, 0)])
async def test_qu_provider_failure_or_quota_uses_rules(catalog, districts, status, quota):
    qu = QueryUnderstanding(provider(status, quota=quota), MemoryCache(), "live")
    parsed, degraded = await qu.parse("тихая сторона", catalog, districts)
    assert parsed.parsed_by == "rules"
    assert any(c.feature_code == "quiet_side" for c in parsed.must + parsed.nice)
    assert "llm" in degraded


async def test_explanation_schema_error_uses_fact_template():
    llm = provider(200, content='{"sentences":"not an array"}')
    facts = [Fact("quiet_side", "Тихая сторона", "match", True, observation_ids=("o1",))]
    result = await Explainer(llm).explain("тихая сторона", "h1", "Отель", facts)
    assert result["generated_by"] == "template"
    assert result["sentences"][0]["observation_ids"] == ["o1"]


@pytest.mark.parametrize(("status", "quota"), [(200, 5), (503, 5), (429, 5), (200, 0)])
async def test_strict_qu_never_uses_rules(monkeypatch, catalog, districts, status, quota):
    from odin_common.llm import LLMUnavailable

    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    qu = QueryUnderstanding(provider(status, quota=quota), MemoryCache(), "live")
    with pytest.raises(LLMUnavailable, match="фолбэк отключён"):
        await qu.parse("тихая сторона", catalog, districts)


async def test_strict_explanation_never_uses_template(monkeypatch):
    from odin_common.llm import LLMUnavailable

    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    facts = [Fact("quiet_side", "Тихая сторона", "match", True, observation_ids=("o1",))]
    with pytest.raises(LLMUnavailable, match="фолбэк отключён"):
        await Explainer(provider(429)).explain("тихая сторона", "h1", "Отель", facts)
