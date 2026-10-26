"""Сервис QU: кэш → LLM → пост-обработка → правила; деградации."""

import pytest
from fakes import MemoryCache
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

from odin_api.application.query_understanding import QueryUnderstanding

LLM_ANSWER = {
    "must": [{"feature_code": "quiet_side", "op": "eq", "value": True, "detail": None, "source_text": "тихий"}],
    "nice": [],
    "location": None,
    "unmapped": [],
}


async def parse(qu, catalog, districts, text="Тихая сторона"):
    return await qu.parse(text, catalog, districts)


async def test_parse_llm_answer_is_postprocessed_and_cached(catalog, districts):
    llm, cache = FakeLLM({"query_understanding": LLM_ANSWER}), MemoryCache()
    qu = QueryUnderstanding(llm, cache, "live")

    first, degraded = await parse(qu, catalog, districts)
    second, _ = await parse(qu, catalog, districts, "  тихая   СТОРОНА ")  # нормализованный текст тот же

    assert first.parsed_by == "llm" and degraded == []
    assert second.must == first.must
    assert len(llm.requests) == 1  # второй раз — из кэша


async def test_parse_request_uses_fast_tier_enum_codes_and_normalized_replay_key(catalog, districts):
    llm = FakeLLM({"query_understanding": LLM_ANSWER})

    await parse(QueryUnderstanding(llm, MemoryCache(), "live"), catalog, districts, "Тихая  Сторона")

    req = llm.requests[0]
    enum = req.schema["properties"]["must"]["items"]["properties"]["feature_code"]["enum"]
    assert req.tier == "fast" and req.replay_key == "тихая сторона"
    assert enum == sorted(e.code for e in catalog)
    assert req.schema["properties"]["location"]["enum"][-1] is None


async def test_parse_cassette_answer_is_marked_cassette(catalog, districts):
    from odin_common.llm.gateway import LLMResult

    class Cassette:
        async def complete_json(self, req):
            return LLMResult(data=LLM_ANSWER, model="cassette", from_cassette=True)

    parsed, _ = await parse(QueryUnderstanding(Cassette(), MemoryCache(), "replay"), catalog, districts)

    assert parsed.parsed_by == "cassette"


@pytest.mark.parametrize(("mode", "expected"), [("live", ["llm"]), ("record", ["llm"]), ("replay", [])])
async def test_parse_llm_unavailable_falls_back_to_rules(catalog, districts, mode, expected):
    qu = QueryUnderstanding(FakeLLM({"query_understanding": LLMUnavailable("нет ключа")}), MemoryCache(), mode)

    parsed, degraded = await parse(qu, catalog, districts)

    assert parsed.parsed_by == "rules" and parsed.must[0].feature_code == "quiet_side"
    assert degraded == expected


async def test_parse_rules_result_is_not_cached(catalog, districts):
    cache = MemoryCache()

    await parse(QueryUnderstanding(FakeLLM(), cache, "live"), catalog, districts)

    assert cache.data == {}


async def test_parse_redis_down_still_works_and_reports_degradation(catalog, districts):
    qu = QueryUnderstanding(FakeLLM({"query_understanding": LLM_ANSWER}), MemoryCache(down=True), "live")

    parsed, degraded = await parse(qu, catalog, districts)

    assert parsed.must and degraded == ["redis"]


async def test_parse_empty_llm_answer_for_nonempty_query_uses_rules(catalog, districts):
    empty = {"must": [], "nice": [], "location": None, "unmapped": []}

    parsed, _ = await parse(QueryUnderstanding(FakeLLM({"query_understanding": empty}), MemoryCache(), "live"),
                            catalog, districts)  # fmt: skip

    assert parsed.parsed_by == "rules" and parsed.must


async def test_parse_garbage_in_cache_is_a_miss(catalog, districts):
    llm, cache = FakeLLM({"query_understanding": LLM_ANSWER}), MemoryCache()
    qu = QueryUnderstanding(llm, cache, "live")
    await parse(qu, catalog, districts)
    for key in cache.data:
        cache.data[key] = "{not json"

    parsed, _ = await parse(qu, catalog, districts)

    assert parsed.must and len(llm.requests) == 2


async def test_parse_new_catalog_entry_changes_cache_key(catalog, districts):
    llm, cache = FakeLLM({"query_understanding": LLM_ANSWER}), MemoryCache()
    qu = QueryUnderstanding(llm, cache, "live")

    await qu.parse("тихая сторона", catalog, districts)
    await qu.parse("тихая сторона", catalog[:-1], districts)

    assert len(cache.data) == 2 and len(llm.requests) == 2


async def test_parse_changed_synonyms_change_cache_key(catalog, districts):
    from dataclasses import replace

    llm, cache = FakeLLM({"query_understanding": LLM_ANSWER}), MemoryCache()
    qu = QueryUnderstanding(llm, cache, "live")
    changed = [replace(catalog[0], synonyms=(*catalog[0].synonyms, "новый синоним")), *catalog[1:]]

    await qu.parse("тихая сторона", catalog, districts)
    await qu.parse("тихая сторона", changed, districts)

    assert len(cache.data) == 2 and len(llm.requests) == 2


async def test_changed_feature_meaning_invalidates_cache(catalog, districts):
    from dataclasses import replace

    llm, cache = FakeLLM({"query_understanding": LLM_ANSWER}), MemoryCache()
    qu = QueryUnderstanding(llm, cache, "live")
    await qu.parse("тихая сторона", catalog, districts)
    changed = [replace(catalog[0], description="Другое определение признака"), *catalog[1:]]
    await qu.parse("тихая сторона", changed, districts)
    assert len(llm.requests) == 2
    assert "Другое определение признака" in llm.requests[-1].system
