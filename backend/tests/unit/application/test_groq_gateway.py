"""Groq HTTP-адаптер на реальных QU/Explanation схемах, без сети."""

import json
from pathlib import Path

import httpx
import pytest
from fakes import MemoryCache
from odin_common.catalog import load_catalog
from odin_common.llm.groq import GroqLLM
from odin_common.llm.groq_quota import GROQ_MODEL, GroqOptions

from odin_api.application.explanation import Explainer
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.domain.entries import to_entry
from odin_api.domain.explain import Fact


def provider(data, *, quota=300):
    def handler(req):
        payload = json.loads(req.content)
        assert payload["response_format"]["type"] == "json_schema"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps(data)},
                    }
                ]
            },
        )

    return GroqLLM(
        "test-key",
        {"smart": GROQ_MODEL, "fast": GROQ_MODEL},
        options=GroqOptions(requests_per_day=quota),
        transport=httpx.MockTransport(handler),
    )


async def test_full_catalog_qu_fits_free_token_budget(districts):
    root = Path(__file__).parents[4]
    specs = load_catalog(root / "catalog/features")
    catalog = [to_entry(s.code, s.model_dump()) for s in specs]
    llm = provider(
        {
            "must": [{"feature_code": "quiet_side", "op": "eq", "value": True, "detail": None, "source_text": "тихий"}],
            "nice": [],
            "location": None,
            "unmapped": [],
        }
    )
    parsed, degraded = await QueryUnderstanding(llm, MemoryCache(), "live").parse("тихий номер", catalog, districts)
    assert parsed.parsed_by == "llm" and not degraded
    assert llm.runtime.daily == 1


@pytest.mark.parametrize("quota", [0, 300])
async def test_qu_invalid_schema_or_quota_uses_rules(catalog, districts, quota):
    parsed, degraded = await QueryUnderstanding(provider({"wrong": True}, quota=quota), MemoryCache(), "live").parse(
        "тихий номер", catalog, districts
    )
    assert parsed.parsed_by == "rules" and "llm" in degraded


async def test_explanation_validates_groq_sentence():
    facts = [Fact("quiet_side", "Тихая сторона", "match", True, observation_ids=("o1",))]
    llm = provider({"sentences": [{"text": "Тихая сторона подтверждена.", "observation_ids": ["o1"]}]})
    result = await Explainer(llm).explain("тихий номер", "h1", "Отель", facts)
    assert result["generated_by"] == "llm"


async def test_explanation_groq_schema_failure_uses_template():
    facts = [Fact("quiet_side", "Тихая сторона", "match", True, observation_ids=("o1",))]
    result = await Explainer(provider({"sentences": "invalid"})).explain("тихий номер", "h1", "Отель", facts)
    assert result["generated_by"] == "template"
