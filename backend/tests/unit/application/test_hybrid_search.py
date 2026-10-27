"""Поиск по данным без API, необязательное LLM-уточнение и расширяемость каталога."""

import asyncio
from dataclasses import replace

import pytest
from fakes import MemoryCache
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

from odin_api.application.explanation import FactExplainer
from odin_api.application.hybrid_query import HybridQueryUnderstanding
from odin_api.domain.explain import Fact


async def test_user_query_keeps_exact_metro_and_marks_unknowns(full_catalog):
    llm = FakeLLM()
    qu = HybridQueryUnderstanding(llm, MemoryCache(), "live", use_llm=True)
    parsed, degraded = await qu.parse(
        "хочу номер с теневой стороной вечером с видом на гору и в 10 минутах пешком от метро", full_catalog, []
    )
    assert [(c.feature_code, c.op, c.value) for c in parsed.must] == [("walk_to_metro", "lte", 10)]
    assert parsed.nice == [] and parsed.unmapped == ["с теневой стороной вечером", "с видом на гору"]
    assert degraded == ["llm"] and len(llm.requests) == 1


async def test_runtime_catalog_addition_is_searchable_without_code_or_llm(catalog):
    llm = FakeLLM()
    qu = HybridQueryUnderstanding(llm, MemoryCache(), "live", use_llm=True)
    new = replace(
        catalog[0],
        code="custom_coworking",
        title="Коворкинг в отеле",
        synonyms=("есть коворкинг",),
        value_type="boolean",
        default_op="eq",
        default_value=True,
    )
    parsed, _ = await qu.parse("хочу отель где есть коворкинг", [*catalog, new], [])
    assert parsed.must[0].feature_code == new.code
    assert llm.requests == []


@pytest.mark.parametrize("failure", [LLMUnavailable("HTTP 429"), LLMUnavailable("quota")])
async def test_unknown_query_remains_usable_and_failure_is_cached(catalog, failure):
    llm = FakeLLM({"query_understanding": failure})
    qu = HybridQueryUnderstanding(llm, MemoryCache(), "live", use_llm=True)
    first, degraded = await qu.parse("подходит для медитации", catalog, [])
    second, _ = await qu.parse("подходит для медитации", catalog, [])
    assert first.unmapped and first == second and "llm" in degraded
    assert len(llm.requests) == 1


async def test_unknown_query_can_be_clarified_once_and_cached(catalog):
    data = {
        "must": [
            {
                "feature_code": "quiet_side",
                "op": "eq",
                "value": True,
                "detail": None,
                "source_text": "подходит для медитации",
            }
        ],
        "nice": [],
        "location": None,
        "unmapped": [],
    }
    llm = FakeLLM({"query_understanding": data})
    qu = HybridQueryUnderstanding(llm, MemoryCache(), "live", use_llm=True)
    parsed, degraded = await qu.parse("подходит для медитации", catalog, [])
    again, _ = await qu.parse("подходит для медитации", catalog, [])
    assert parsed.parsed_by == "llm" and parsed == again and not degraded
    assert len(llm.requests) == 1


async def test_slow_clarification_is_cancelled_without_failing_search(catalog):
    class SlowLLM:
        async def complete_json(self, req):
            await asyncio.Event().wait()

    qu = HybridQueryUnderstanding(SlowLLM(), MemoryCache(), "live", use_llm=True, timeout_s=0.01)
    parsed, degraded = await asyncio.wait_for(qu.parse("для медитации", catalog, []), 0.2)
    assert parsed.parsed_by == "rules" and parsed.unmapped and "llm" in degraded


async def test_fact_explanation_never_needs_llm_even_in_strict_mode(monkeypatch):
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    llm = FakeLLM()
    facts = [Fact("metro", "Метро", "match", 8, "min", observation_ids=("obs1",), sources=("graphhopper",))]
    result = await FactExplainer(llm).explain("метро", "h1", "Отель", facts)
    assert result["generated_by"] == "template" and result["sentences"][0]["observation_ids"] == ["obs1"]
    assert "8" in result["text"] and llm.requests == []


async def test_catalog_match_prefers_the_room_specific_synonym(full_catalog):
    llm = FakeLLM(
        {
            "query_understanding": {
                "must": [
                    {"feature_code": "quiet_side", "op": "eq", "value": True, "detail": None, "source_text": "тихий"}
                ],
                "nice": [],
                "location": None,
                "unmapped": [],
            }
        }
    )
    qu = HybridQueryUnderstanding(llm, MemoryCache(), "live", use_llm=True)
    parsed, _ = await qu.parse("С парковкой и тихим номером", full_catalog, [])
    assert [c.feature_code for c in parsed.must] == ["parking", "quiet_room"]
    assert not parsed.unmapped


async def test_partial_llm_reply_keeps_unresolved_user_conditions(full_catalog):
    llm = FakeLLM(
        {
            "query_understanding": {
                "must": [
                    {
                        "feature_code": "rooftop",
                        "op": "eq",
                        "value": True,
                        "detail": None,
                        "source_text": "с обзорной крышей",
                    }
                ],
                "nice": [],
                "location": None,
                "unmapped": [],
            }
        }
    )
    parsed, _ = await HybridQueryUnderstanding(llm, MemoryCache(), "live", use_llm=True).parse(
        "с парковкой, с обзорной крышей и гипоаллергенными подушками", full_catalog, []
    )
    assert any("подушками" in text for text in parsed.unmapped)
    assert any(c.feature_code == "parking" for c in parsed.must)


async def test_trip_month_is_not_an_unknown_phrase_and_skips_llm(full_catalog):
    llm = FakeLLM()
    qu = HybridQueryUnderstanding(llm, MemoryCache(), "live", use_llm=True)

    parsed, degraded = await qu.parse("в 10 минутах пешком от метро в декабре", full_catalog, [])

    assert [c.feature_code for c in parsed.must] == ["walk_to_metro"] and parsed.unmapped == []
    assert degraded == [] and llm.requests == []  # даты поездки не уточняем у модели
