"""Query Understanding: кэш → LLM (строгая схема) → пост-обработка → фолбэк на правила."""

import asyncio
import hashlib
import json

import structlog
from odin_common.llm import LLMPort, LLMRequest, LLMUnavailable, normalize_text
from odin_common.llm.policy import require_fallback

from odin_api.application.errors import CacheUnavailable
from odin_api.application.ports import Cache
from odin_api.application.prompts import QUERY_UNDERSTANDING
from odin_api.application.qu_prompt import build_schema, build_system
from odin_api.domain.models import CatalogEntry, District, ParsedQuery
from odin_api.domain.qu_or import attach_or_groups
from odin_api.domain.qu_post import postprocess
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.qu_text import tokenize
from odin_api.domain.qu_unit import attach_unit_filter
from odin_api.domain.trip_text import without_trip_words

log = structlog.get_logger()
CACHE_TTL_S = 24 * 3600


class QueryUnderstanding:
    def __init__(self, llm: LLMPort, cache: Cache, llm_mode: str, *, timeout_s: float = 12.0) -> None:
        self.llm, self.cache, self.llm_mode = llm, cache, llm_mode
        self.timeout_s = timeout_s

    async def parse(
        self, text: str, catalog: list[CatalogEntry], districts: list[District]
    ) -> tuple[ParsedQuery, list[str]]:
        """Возвращает разобранный запрос и список деградаций (`redis`, `llm`)."""
        degraded: list[str] = []
        key = _cache_key(text, catalog, districts)
        cached = await self._cache_get(key, degraded)
        if cached is not None:
            return _no_trip_words(cached), degraded
        parsed = await self._ask_llm(text, catalog, districts, degraded)
        if parsed is None:
            require_fallback("Query Understanding не вернул пригодный разбор")
            return _no_trip_words(parse_rules(text, catalog, districts)), degraded
        await self._cache_set(key, parsed, degraded)
        return _no_trip_words(parsed), degraded

    async def _ask_llm(
        self, text: str, catalog: list[CatalogEntry], districts: list[District], degraded: list[str]
    ) -> ParsedQuery | None:
        request = LLMRequest(
            purpose="query_understanding",
            tier="fast",
            system=build_system(catalog, districts),
            user=text,
            schema=build_schema(catalog, districts),
            replay_key=normalize_text(text),
            max_tokens=1500,
        )
        try:
            result = await asyncio.wait_for(self.llm.complete_json(request), timeout=self.timeout_s)
        except (LLMUnavailable, TimeoutError) as exc:
            require_fallback(str(exc) or "таймаут Query Understanding")
            if self.llm_mode != "replay":  # в replay промах кассеты — штатный путь, не деградация
                degraded.append("llm")
            log.info("qu_llm_unavailable", reason=str(exc) or "LLM response deadline exceeded")
            return None
        parsed = postprocess(
            result.data,
            {e.code: e for e in catalog},
            {d.code for d in districts},
            "cassette" if result.from_cassette else "llm",
        )
        # пустой разбор непустого запроса — ответ LLM бесполезен, отдаём правилам
        tokens = tokenize(text)
        # этаж/сторону и «или» LLM не размечает
        parsed = attach_or_groups(attach_unit_filter(parsed, text, tokens), tokens)
        return parsed if parsed.must or parsed.nice or parsed.unmapped or parsed.unit_filter else None

    async def _cache_get(self, key: str, degraded: list[str]) -> ParsedQuery | None:
        try:
            raw = await self.cache.get(key)
        except CacheUnavailable:
            degraded.append("redis")
            return None
        try:
            return ParsedQuery.model_validate_json(raw) if raw else None
        except ValueError:
            return None  # битая запись кэша = промах

    async def _cache_set(self, key: str, parsed: ParsedQuery, degraded: list[str]) -> None:
        try:
            await self.cache.set(key, parsed.model_dump_json(), CACHE_TTL_S)
        except CacheUnavailable:
            if "redis" not in degraded:
                degraded.append("redis")


def _no_trip_words(parsed: ParsedQuery) -> ParsedQuery:
    """Месяцы и сезоны из нераспознанного — даты поездки (search: trip_in_text), не заявка на новый признак."""
    return parsed.model_copy(update={"unmapped": without_trip_words(parsed.unmapped)})


def _cache_key(text: str, catalog: list[CatalogEntry], districts: list[District]) -> str:
    """Каталог входит в ключ целиком (коды, синонимы, умолчания): правка синонимов меняет разбор, кэш не мешает."""
    entries = sorted(
        [
            e.code,
            e.title,
            e.description,
            e.level,
            sorted(e.synonyms),
            e.default_op,
            e.default_value,
            list(e.detail_keys),
        ]
        for e in catalog
    )
    fingerprint = json.dumps([entries, sorted(d.code for d in districts)], ensure_ascii=False, default=str)
    return "qu5:" + hashlib.sha256((normalize_text(text) + fingerprint + QUERY_UNDERSTANDING).encode()).hexdigest()
