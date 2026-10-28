"""Поиск: разбор запроса → кандидаты → скоринг (domain) → объяснения → pending-признаки → search_log."""

import time

import structlog
from odin_common.clock import Clock, SystemClock
from odin_common.feature_policy import search_request_decision

from odin_api.application.attention_warnings import attention_codes, attention_warnings
from odin_api.application.catalog import CatalogService
from odin_api.application.errors import NotFound
from odin_api.application.explanation import Explainer
from odin_api.application.hotel_name_search import by_hotel_name
from odin_api.application.metrics import SEARCH_LATENCY, SEARCH_REQUESTS, SEARCH_UNMAPPED
from odin_api.application.ports import EventsPort, HotelStore, Json, SearchStore
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.application.scenario_parts import part_codes, scenario_index
from odin_api.application.search_explanations import EXPLAIN_TIMEOUT_S, district_title, explain_results
from odin_api.application.search_views import result_views
from odin_api.domain.entries import to_entry
from odin_api.domain.models import CatalogEntry, ParsedQuery, Ranked
from odin_api.domain.qu_correction import correct_catalog_typos
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.query_safety import unsafe_query
from odin_api.domain.scoring import partition_rank
from odin_api.domain.trip import make_trip
from odin_api.domain.trip_text import trip_in_text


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
        clock: Clock | None = None,
    ) -> None:
        self.store, self.hotels, self.qu, self.explainer, self.catalog = store, hotels, qu, explainer, catalog
        self.events, self.clock = events, clock or SystemClock()

    async def search(
        self, query: str, limit: int, create_missing: bool, date_from: str | None = None, date_to: str | None = None
    ) -> Json:
        started = time.perf_counter()
        entries = {code: to_entry(code, spec) for code, spec in await self.store.feature_specs()}
        query, parsed, degraded, decision = await self._parse(query, list(entries.values()))
        hotel_ids, note = await by_hotel_name(self.store, parsed, query, decision)
        body = await self._evaluate(
            query,
            limit,
            parsed,
            entries,
            create=create_missing,
            date_from=date_from,
            date_to=date_to,
            decision=decision,
            hotel_ids=hotel_ids,
            note=note,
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

    async def _parse(self, query: str, entries: list[CatalogEntry]) -> tuple[str, ParsedQuery, list[str], str]:
        districts = await self.store.districts()
        decision = "rejected" if unsafe_query(query) else search_request_decision(query)
        if decision == "allowed":
            query = correct_catalog_typos(query, entries, districts)
            parsed, degraded = await self.qu.parse(query, entries, districts)
            return query, parsed, degraded, decision
        query = "Недопустимый запрос" if decision == "rejected" else query
        return query, ParsedQuery(unmapped=[query], parsed_by="rules"), [], decision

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
        note: str | None = None,
    ) -> Json:
        decision = decision or search_request_decision(query)
        codes = sorted({c.feature_code for c, _ in parsed.conditions()})
        candidates = []
        if decision == "allowed":
            candidates = await self.store.candidates(codes, parsed.location, hotel_ids=hotel_ids)
        trip = make_trip(date_from, date_to) or trip_in_text(query, self.clock.now().date())
        ranked, uncertain = partition_rank(candidates, parsed, limit, trip)
        found_note = (note, note) if note else await self._district_note(parsed)
        pending = await self._pending_for(
            decision, refresh=refresh, parsed=parsed, ranked=ranked + uncertain, create=create, query=query
        )
        return {
            "query": query,
            "parsed": parsed.model_dump(mode="json", exclude_none=True),
            "results": await self._results(query, ranked, entries, parsed.unmapped, refresh=refresh, note=found_note),
            "needs_verification": await self._results(query, uncertain, entries, parsed.unmapped, note=found_note),
            "pending_features": pending,
        }

    async def _district_note(self, parsed: ParsedQuery) -> tuple[str, str] | None:
        """Запрос только с районом («отель в Грасии»): объясняем, за что отель попал в выдачу."""
        if not parsed.location:
            return None
        name = district_title(parsed.location, await self.store.districts())
        if not name:
            return None
        prefix = f"Отель в районе {name}."
        instead = f"{prefix[:-1]} — других условий в запросе не было, показаны по алфавиту."
        return prefix, instead

    async def _pending_for(
        self,
        decision: str,
        *,
        refresh: bool,
        parsed: ParsedQuery,
        ranked: list[Ranked],
        create: bool,
        query: str,
    ) -> list[Json]:
        if decision == "rejected":
            return [
                {
                    "text": query,
                    "request_id": None,
                    "feature_code": None,
                    "status": "rejected",
                    "message": "Запрос содержит недопустимые инструкции или данные",
                }
            ]
        if refresh:
            return await self.catalog.pending(parsed.unmapped, False)
        return await self._pending(parsed, ranked[:5], create)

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
        self, query: str, limit: int, create_missing: bool, date_from: str | None = None, date_to: str | None = None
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
        note: tuple[str | None, str | None] | None = None,
    ) -> list[Json]:
        if not ranked:
            return []
        summaries = await self.hotels.summaries([r.hotel_id for r in ranked])
        obs_ids = sorted({i for r in ranked for m in r.matches for i in m.observation_ids})
        sources = await self.store.observation_sources(obs_ids)
        states = await self.store.research_states(
            [r.hotel_id for r in ranked], sorted({m.feature_code for r in ranked for m in r.matches})
        )
        explanations = await explain_results(
            self.explainer,
            query,
            ranked,
            entries=entries,
            sources=sources,
            unmapped=unmapped or [],
            refresh=refresh,
            timeout_s=EXPLAIN_TIMEOUT_S,
            note=note,
        )
        codes = part_codes(ranked, entries)
        wanted = sorted(set(codes) | set(attention_codes(entries)))
        views = await self.hotels.feature_views([r.hotel_id for r in ranked], codes=wanted) if wanted else []
        parts, attention = scenario_index(views, ranked, entries), attention_warnings(views, ranked, entries)
        return result_views(ranked, summaries, entries, states, explanations, parts=parts, attention=attention)


def _observe(parsed: ParsedQuery, elapsed: float) -> None:
    SEARCH_REQUESTS.labels(parsed.parsed_by).inc()
    SEARCH_LATENCY.observe(elapsed)
    if parsed.unmapped:
        SEARCH_UNMAPPED.inc()
