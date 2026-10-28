"""Построение объяснений для ранжированных результатов поиска."""

import asyncio
import time
from typing import Any

from odin_api.application.batch_explanation import BatchExplainer, explain_batch
from odin_api.application.explanation import Explainer, FactExplainer, fallback, to_facts
from odin_api.application.metrics import EXPLAIN_LATENCY
from odin_api.domain.models import CatalogEntry, District, Ranked

EXPLAIN_TIMEOUT_S = 5.0


async def explain_results(
    explainer: Explainer,
    query: str,
    ranked: list[Ranked],
    *,
    entries: dict[str, CatalogEntry],
    sources: dict[str, str],
    unmapped: list[str],
    refresh: bool,
    timeout_s: float = EXPLAIN_TIMEOUT_S,
    note: tuple[str | None, str | None] | None = None,
) -> list[dict[str, Any]]:
    started = time.perf_counter()
    explanations = await _make_explanations(
        explainer,
        query,
        ranked,
        entries=entries,
        sources=sources,
        unmapped=unmapped,
        refresh=refresh,
        timeout_s=timeout_s,
    )
    if unmapped and isinstance(explainer, FactExplainer):
        for explanation in explanations:
            explanation["text"] += " Пока не проверено: " + "; ".join(unmapped) + "."
    if note:
        for explanation in explanations:
            _name_note(explanation, note)
    EXPLAIN_LATENCY.observe(time.perf_counter() - started)
    return explanations


def _name_note(explanation: dict[str, Any], note: tuple[str | None, str | None]) -> None:
    """Запрос только с районом или названием отеля: объясняем, за что отель попал в выдачу."""
    if explanation.get("sentences"):
        return  # уже есть проверенные факты
    prefix, instead_empty = note
    if instead_empty and explanation["text"] in _GENERIC:
        explanation["text"] = instead_empty
    elif prefix:
        explanation["text"] = f"{prefix} {explanation['text']}"


def district_title(code: str | None, districts: list[District]) -> str | None:
    """Русское имя района для объяснения («Отель в районе Грасия»)."""
    if not code:
        return None
    found = next((d for d in districts if d.code == code), None)
    if found is None:
        return None
    name = found.aliases[0] if found.aliases else found.name
    return name[:1].upper() + name[1:]


_GENERIC = (
    "В запросе не нашлось условий из каталога — отели показаны по алфавиту.",
    "Пока нет подтверждённых данных по условиям запроса.",
)


async def _make_explanations(
    explainer: Explainer,
    query: str,
    ranked: list[Ranked],
    *,
    entries: dict[str, CatalogEntry],
    sources: dict[str, str],
    unmapped: list[str],
    refresh: bool,
    timeout_s: float,
) -> list[dict[str, Any]]:
    if refresh:
        return [fallback(to_facts(r.matches, entries, sources)) for r in ranked]
    if isinstance(explainer, BatchExplainer):
        facts = {r.hotel_id: (r.name, to_facts(r.matches, entries, sources)) for r in ranked}
        batch = await explain_batch(explainer, query, facts, unmapped)
        return [batch[r.hotel_id] for r in ranked]
    return await asyncio.gather(
        *(_explain(explainer, query, r, entries=entries, sources=sources, timeout_s=timeout_s) for r in ranked)
    )


async def _explain(
    explainer: Explainer,
    query: str,
    ranked: Ranked,
    *,
    entries: dict[str, CatalogEntry],
    sources: dict[str, str],
    timeout_s: float,
) -> dict[str, Any]:
    facts = to_facts(ranked.matches, entries, sources)
    try:
        return await asyncio.wait_for(explainer.explain(query, ranked.hotel_id, ranked.name, facts), timeout_s)
    except TimeoutError:
        return fallback(facts)
