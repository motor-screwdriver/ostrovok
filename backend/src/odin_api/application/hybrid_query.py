"""Каталог прежде API: точные условия локально, ограниченное LLM-уточнение неизвестного запроса."""

import asyncio
from dataclasses import replace

from odin_common.llm import LLMPort, LLMRequest, LLMUnavailable, normalize_text
from odin_common.llm.validation import validate_data

from odin_api.application.errors import CacheUnavailable
from odin_api.application.ports import Cache
from odin_api.application.qu_prompt import build_schema, build_system
from odin_api.application.query_understanding import QueryUnderstanding, _cache_key, _no_trip_words
from odin_api.domain.models import CatalogEntry, District, ParsedQuery
from odin_api.domain.qu_post import postprocess
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.qu_text import tokenize
from odin_api.domain.qu_unit import attach_unit_filter


class HybridQueryUnderstanding(QueryUnderstanding):
    def __init__(
        self, llm: LLMPort, cache: Cache, llm_mode: str, *, use_llm: bool = False, timeout_s: float = 2.0
    ) -> None:
        super().__init__(llm, cache, llm_mode, timeout_s=timeout_s)
        self.use_llm = use_llm and llm_mode in {"live", "record"}

    async def parse(
        self, text: str, catalog: list[CatalogEntry], districts: list[District]
    ) -> tuple[ParsedQuery, list[str]]:
        local = _no_trip_words(parse_rules(text, catalog, districts))  # «в декабре» — даты, не признак
        # Частично разобранный запрос уже пригоден для поиска. Не отдаём точные числа на пересмотр модели.
        if not local.unmapped or not self.use_llm:
            return local, []
        degraded: list[str] = []
        key = "hybrid2:" + _cache_key(text, catalog, districts)
        cached = await self._cache_get(key, degraded)
        if cached is not None:
            return _no_trip_words(cached), degraded
        parsed = await self._clarify("; ".join(local.unmapped), catalog, districts, degraded)
        chosen = _merge(local, parsed, text, catalog) if parsed else local
        # Промах/429 также кэшируем ненадолго, чтобы повторы не сжигали квоту.
        await self._save(key, chosen, degraded, 3600 if parsed else 60)
        return _no_trip_words(chosen), degraded

    async def _clarify(
        self, text: str, catalog: list[CatalogEntry], districts: list[District], degraded: list[str]
    ) -> ParsedQuery | None:
        schema = build_schema(catalog, districts)
        req = LLMRequest(
            "query_understanding",
            "fast",
            _compact_system(catalog, districts),
            text,
            schema,
            replay_key=normalize_text(text),
            max_tokens=700,
        )
        try:
            result = await asyncio.wait_for(self.llm.complete_json(req), self.timeout_s)
            validate_data(result.data, schema)
            parsed = postprocess(result.data, {e.code: e for e in catalog}, {d.code for d in districts}, "llm")
        except (LLMUnavailable, TimeoutError):
            degraded.append("llm")
            return None
        if not parsed.conditions() and not parsed.location:
            return None
        return attach_unit_filter(parsed, text, tokenize(text))

    async def _save(self, key: str, parsed: ParsedQuery, degraded: list[str], ttl: int) -> None:
        try:
            await self.cache.set(key, parsed.model_dump_json(), ttl)
        except CacheUnavailable:
            if "redis" not in degraded:
                degraded.append("redis")


def _compact_system(catalog: list[CatalogEntry], districts: list[District]) -> str:
    # ponytail: весь каталог без длинных синонимов; при росте за 200 признаков — предварительный отбор.
    compact = [replace(e, synonyms=(), description=e.description[:80]) for e in catalog]
    return build_system(compact, districts) + "\nЕсли есть сомнение в точности соответствия, сохраняй фразу в unmapped."


def _merge(local: ParsedQuery, extra: ParsedQuery, text: str, catalog: list[CatalogEntry]) -> ParsedQuery:
    seen = {c.key() for c, _ in local.conditions()}

    def words(value: str) -> set[str]:
        return {t.stem for t in tokenize(value) if t.kind == "word"}

    resolved = {u for u in local.unmapped if any(words(c.source_text or "") == words(u) for c, _ in extra.conditions())}
    must = local.must + [c for c in extra.must if c.key() not in seen]
    nice = local.nice + [c for c in extra.nice if c.key() not in seen]
    pending = list(dict.fromkeys([*(u for u in local.unmapped if u not in resolved), *extra.unmapped]))
    return local.model_copy(
        update={
            "must": must,
            "nice": nice,
            "location": local.location or extra.location,
            "unmapped": pending,
            "parsed_by": extra.parsed_by,
        }
    )
