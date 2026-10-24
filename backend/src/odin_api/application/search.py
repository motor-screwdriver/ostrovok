"""Поиск: разбор запроса → кандидаты → скоринг (domain) → объяснения → pending-признаки → search_log."""

import asyncio
import time
from typing import Any

import structlog

from odin_api.application.batch_explanation import BatchExplainer, explain_batch
from odin_api.application.catalog import CatalogService
from odin_api.application.explanation import Explainer, FactExplainer, fallback, to_facts
from odin_api.application.metrics import EXPLAIN_LATENCY, SEARCH_LATENCY, SEARCH_REQUESTS, SEARCH_UNMAPPED
from odin_api.application.ports import EventsPort, HotelStore, Json, SearchStore
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.application.trip_events import EVENTS_CODE, with_trip_events
from odin_api.domain.entries import to_entry
from odin_api.domain.models import CatalogEntry, Match, ParsedQuery, Ranked
from odin_api.domain.scoring import rank
from odin_api.domain.trip import make_trip

log = structlog.get_logger()
EXPLAIN_TIMEOUT_S = 5.0  # QU (8 с) + объяснения (5 с) оставляют запас до таймаута UI (30 с).


class SearchService:
    def __init__(
        self,
        store: SearchStore,
        hotels: HotelStore,
        qu: QueryUnderstanding,
        explainer: Explainer,
        catalog: CatalogService,
        *,
        events: EventsPort | None = None,
    ) -> None:
        self.store, self.hotels, self.qu, self.explainer, self.catalog = store, hotels, qu, explainer, catalog
        self.events = events

    async def search(
        self,
        query: str,
        limit: int,
        create_missing: bool,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> Json:
        started = time.perf_counter()
        specs = await self.store.feature_specs()
        entries = {code: to_entry(code, spec) for code, spec in specs}
        districts = await self.store.districts()
        parsed, degraded = await self.qu.parse(query, list(entries.values()), districts)
        codes = sorted({c.feature_code for c, _ in parsed.conditions()})
        candidates = await self.store.candidates(codes, parsed.location)
        trip = make_trip(date_from, date_to)
        if trip and EVENTS_CODE in codes:  # события зависят от дат: считаем на лету для лучших кандидатов
            candidates, lost = await with_trip_events(self.events, candidates, parsed, trip, limit)
            degraded += [d for d in lost if d not in degraded]
        ranked = rank(candidates, parsed, limit, trip)
        results = await self._results(query, ranked, entries, parsed.unmapped)
        pending = await self.catalog.pending(parsed.unmapped, create_missing)
        elapsed = time.perf_counter() - started
        query_id = await self.store.log_search(
            query,
            parsed.model_dump(mode="json", exclude_none=True),
            parsed.unmapped,
            len(results),
            round(elapsed * 1000, 1),
        )
        _observe(parsed, elapsed)
        return {
            "query_id": query_id,
            "query": query,
            "parsed": parsed.model_dump(mode="json", exclude_none=True),
            "results": results,
            "pending_features": pending,
            "degraded": degraded,
        }

    async def _results(
        self, query: str, ranked: list[Ranked], entries: dict[str, CatalogEntry], unmapped: list[str] | None = None
    ) -> list[Json]:
        if not ranked:
            return []
        summaries = await self.hotels.summaries([r.hotel_id for r in ranked])
        obs_ids = sorted({i for r in ranked for m in r.matches for i in m.observation_ids})
        sources = await self.store.observation_sources(obs_ids)
        started = time.perf_counter()
        if isinstance(self.explainer, BatchExplainer):
            facts = {r.hotel_id: (r.name, to_facts(r.matches, entries, sources)) for r in ranked}
            batch = await explain_batch(self.explainer, query, facts, unmapped or [])
            explanations = [batch[r.hotel_id] for r in ranked]
        else:
            explanations = await asyncio.gather(*(self._explain(query, r, entries, sources) for r in ranked))
        if unmapped and isinstance(self.explainer, FactExplainer):
            for explanation in explanations:
                explanation["text"] += " Пока не проверено: " + "; ".join(unmapped) + "."
        EXPLAIN_LATENCY.observe(time.perf_counter() - started)
        return [
            {
                "hotel": summaries[r.hotel_id],
                "score": r.score,
                "matches": [_match_view(m, entries) for m in r.matches],
                "explanation": explanation,
            }
            for r, explanation in zip(ranked, explanations, strict=True)
            if r.hotel_id in summaries
        ]

    async def _explain(
        self, query: str, r: Ranked, entries: dict[str, CatalogEntry], sources: dict[str, str]
    ) -> dict[str, Any]:
        facts = to_facts(r.matches, entries, sources)
        try:
            return await asyncio.wait_for(self.explainer.explain(query, r.hotel_id, r.name, facts), EXPLAIN_TIMEOUT_S)
        except TimeoutError:
            return fallback(facts)


def _match_view(m: Match, entries: dict[str, CatalogEntry]) -> Json:
    entry = entries.get(m.feature_code)
    return {
        "feature_code": m.feature_code,
        "title": entry.title if entry else m.feature_code,
        "status": m.status,
        "required": m.required,
        "value": m.value,
        "details": m.details,
        "unit": entry.unit if entry else None,
        "confidence": m.confidence,
        "unit_id": m.unit_id,
        "unit_label": m.unit_label,
        "observation_ids": list(m.observation_ids),
    }


def _observe(parsed: ParsedQuery, elapsed: float) -> None:
    SEARCH_REQUESTS.labels(parsed.parsed_by).inc()
    SEARCH_LATENCY.observe(elapsed)
    if parsed.unmapped:
        SEARCH_UNMAPPED.inc()
