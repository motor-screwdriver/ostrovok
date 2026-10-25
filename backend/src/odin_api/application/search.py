"""Поиск: разбор запроса → кандидаты → скоринг (domain) → объяснения → pending-признаки → search_log."""

import asyncio
import time
from typing import Any

import structlog
from odin_common.feature_policy import search_request_decision

from odin_api.application.batch_explanation import BatchExplainer, explain_batch
from odin_api.application.catalog import CatalogService
from odin_api.application.errors import NotFound
from odin_api.application.explanation import Explainer, FactExplainer, fallback, to_facts
from odin_api.application.metrics import EXPLAIN_LATENCY, SEARCH_LATENCY, SEARCH_REQUESTS, SEARCH_UNMAPPED
from odin_api.application.ports import EventsPort, HotelStore, Json, SearchStore
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.application.search_progress import match_view
from odin_api.domain.entries import to_entry
from odin_api.domain.models import CatalogEntry, ParsedQuery, Ranked
from odin_api.domain.qu_correction import correct_catalog_typos
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.query_safety import unsafe_query
from odin_api.domain.scoring import partition_rank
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
        entries = {code: to_entry(code, spec) for code, spec in await self.store.feature_specs()}
        districts = await self.store.districts()
        decision = "rejected" if unsafe_query(query) else search_request_decision(query)
        if decision == "allowed":
            query = correct_catalog_typos(query, list(entries.values()), districts)
            parsed, degraded = await self.qu.parse(query, list(entries.values()), districts)
        else:
            query = "Недопустимый запрос" if decision == "rejected" else query
            parsed, degraded = ParsedQuery(unmapped=[query], parsed_by="rules"), []
        body = await self._evaluate(
            query,
            limit,
            parsed,
            entries,
            create=create_missing,
            date_from=date_from,
            date_to=date_to,
            decision=decision,
        )
        elapsed = time.perf_counter() - started
        saved = {
            **body["parsed"],
            "_context": {
                "limit": limit,
                "date_from": date_from,
                "date_to": date_to,
                "catalog_codes": sorted(entries),
                "hotel_ids": [r["hotel"]["id"] for r in body["results"] + body["needs_verification"]],
            },
        }
        body["query_id"] = await self.store.log_search(
            query, saved, parsed.unmapped, len(body["results"]), round(elapsed * 1000, 1)
        )
        body["degraded"] = degraded
        _observe(parsed, elapsed)
        return body

    async def refresh(self, query_id: str) -> Json:
        saved = await self.store.saved_search(query_id)
        if saved is None:
            raise NotFound("Поиск истёк; отправьте запрос снова")
        data = dict(saved["parsed"])
        context = data.pop("_context", {})
        parsed = ParsedQuery.model_validate(data)
        entries = {code: to_entry(code, spec) for code, spec in await self.store.feature_specs()}
        if sorted(entries) != context.get("catalog_codes"):
            local = parse_rules(saved["query"], list(entries.values()), await self.store.districts())
            if len(local.unmapped) < len(parsed.unmapped):
                parsed = local
        body = await self._evaluate(
            saved["query"],
            context.get("limit", 15),
            parsed,
            entries,
            create=False,
            date_from=context.get("date_from"),
            date_to=context.get("date_to"),
            refresh=True,
            hotel_ids=None,
        )
        return {**body, "query_id": query_id, "degraded": []}

    async def _evaluate(
        self,
        query: str,
        limit: int,
        parsed: ParsedQuery,
        entries: dict[str, CatalogEntry],
        *,
        create: bool,
        date_from: str | None,
        date_to: str | None,
        refresh: bool = False,
        hotel_ids: list[str] | None = None,
        decision: str | None = None,
    ) -> Json:
        decision = decision or search_request_decision(query)
        codes = sorted({c.feature_code for c, _ in parsed.conditions()})
        candidates = []
        if decision == "allowed":
            candidates = await self.store.candidates(codes, parsed.location, hotel_ids=hotel_ids)
        ranked, uncertain = partition_rank(candidates, parsed, limit, make_trip(date_from, date_to))
        if decision == "rejected":
            pending = [
                {
                    "text": query,
                    "request_id": None,
                    "feature_code": None,
                    "status": "rejected",
                    "message": "Запрос содержит недопустимые инструкции или данные",
                }
            ]
        elif refresh:
            pending = await self.catalog.pending(parsed.unmapped, False)
        else:
            pending = await self._pending(parsed, (ranked + uncertain)[:5], create)
        return {
            "query": query,
            "parsed": parsed.model_dump(mode="json", exclude_none=True),
            "results": await self._results(query, ranked, entries, parsed.unmapped, refresh=refresh),
            "needs_verification": await self._results(query, uncertain, entries, parsed.unmapped, refresh=True),
            "pending_features": pending,
        }

    async def _pending(self, parsed: ParsedQuery, ranked: list[Ranked], create: bool) -> list[Json]:
        if create:
            hotel_ids = [r.hotel_id for r in ranked[:5]]
            pending = await self.catalog.pending(parsed.unmapped, True, hotel_ids=hotel_ids)
        else:
            pending = await self.catalog.pending(parsed.unmapped, False)

        # Исследование существующих характеристик не зависит от создания новых FeatureSpec.
        try:
            await self.catalog.research_missing(ranked[:5])
        except Exception:
            structlog.get_logger(__name__).exception("research_missing_enqueue_failed")

        return pending

    async def reels(
        self,
        query: str,
        limit: int,
        create_missing: bool,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> Json:
        """Тот же поиск, но каждый результат несёт медиа: видео или до 10 фото для слайдшоу."""
        response = await self.search(query, limit, create_missing, date_from, date_to)
        media = await self.hotels.reel_media([r["hotel"]["id"] for r in response["results"]])
        no_media: Json = {"video_url": None, "photos": []}
        results = [{**r, **media.get(r["hotel"]["id"], no_media)} for r in response["results"]]
        # Медиа обогащает карточки, сохраняя порядок совпадений основного поиска.
        response["results"] = results
        return response

    async def _results(
        self,
        query: str,
        ranked: list[Ranked],
        entries: dict[str, CatalogEntry],
        unmapped: list[str] | None = None,
        *,
        refresh: bool = False,
    ) -> list[Json]:
        if not ranked:
            return []
        summaries = await self.hotels.summaries([r.hotel_id for r in ranked])
        obs_ids = sorted({i for r in ranked for m in r.matches for i in m.observation_ids})
        sources = await self.store.observation_sources(obs_ids)
        states = await self.store.research_states(
            [r.hotel_id for r in ranked], sorted({m.feature_code for r in ranked for m in r.matches})
        )
        explanations = await self._explanations(query, ranked, entries, sources, unmapped or [], refresh=refresh)
        return [
            {
                "hotel": summaries[r.hotel_id],
                "score": r.score,
                "matched_count": r.matched_count,
                "total_conditions": r.total_conditions,
                "independently_verified_count": r.independently_verified_count,
                "matches": [
                    match_view(m, entries, states.get(f"{r.hotel_id}/{m.feature_code}", {})) for m in r.matches
                ],
                "explanation": explanation,
            }
            for r, explanation in zip(ranked, explanations, strict=True)
            if r.hotel_id in summaries
        ]

    async def _explanations(
        self,
        query: str,
        ranked: list[Ranked],
        entries: dict[str, CatalogEntry],
        sources: dict[str, str],
        unmapped: list[str],
        *,
        refresh: bool,
    ) -> list[Json]:
        started = time.perf_counter()
        if refresh:
            explanations = [fallback(to_facts(r.matches, entries, sources)) for r in ranked]
        elif isinstance(self.explainer, BatchExplainer):
            facts = {r.hotel_id: (r.name, to_facts(r.matches, entries, sources)) for r in ranked}
            batch = await explain_batch(self.explainer, query, facts, unmapped or [])
            explanations = [batch[r.hotel_id] for r in ranked]
        else:
            explanations = await asyncio.gather(*(self._explain(query, r, entries, sources) for r in ranked))
        if unmapped and isinstance(self.explainer, FactExplainer):
            for explanation in explanations:
                explanation["text"] += " Пока не проверено: " + "; ".join(unmapped) + "."
        EXPLAIN_LATENCY.observe(time.perf_counter() - started)
        return explanations

    async def _explain(
        self, query: str, r: Ranked, entries: dict[str, CatalogEntry], sources: dict[str, str]
    ) -> dict[str, Any]:
        facts = to_facts(r.matches, entries, sources)
        try:
            return await asyncio.wait_for(self.explainer.explain(query, r.hotel_id, r.name, facts), EXPLAIN_TIMEOUT_S)
        except TimeoutError:
            return fallback(facts)


def _observe(parsed: ParsedQuery, elapsed: float) -> None:
    SEARCH_REQUESTS.labels(parsed.parsed_by).inc()
    SEARCH_LATENCY.observe(elapsed)
    if parsed.unmapped:
        SEARCH_UNMAPPED.inc()
