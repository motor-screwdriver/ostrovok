"""Даты поездки и признак «события рядом»: считаем на лету через MCP для лучших кандидатов, с деградацией."""

from dataclasses import replace

from odin_api.application.ports import EventsPort
from odin_api.domain.models import Candidate, ParsedQuery
from odin_api.domain.scoring import legacy_rank as rank
from odin_api.domain.trip import Trip

EVENTS_CODE = "events_on_dates"
POOL_MIN, POOL_MAX = 40, 60


def _without_events(parsed: ParsedQuery) -> ParsedQuery:
    must = [c for c in parsed.must if c.feature_code != EVENTS_CODE]
    nice = [c for c in parsed.nice if c.feature_code != EVENTS_CODE]
    return parsed.model_copy(update={"must": must, "nice": nice})


async def with_trip_events(
    events: EventsPort | None, candidates: list[Candidate], parsed: ParsedQuery, trip: Trip, limit: int
) -> tuple[list[Candidate], list[str]]:
    """Лучшие кандидаты по остальным условиям получают число событий на даты поездки вместо сохранённого значения.

    Возвращает (кандидаты для финального скоринга, деградации). Без MCP или при сбое остаются сохранённые значения."""
    if events is None:
        return candidates, ["mcp:city"]
    pool_ids = {r.hotel_id for r in rank(candidates, _without_events(parsed), min(max(limit * 3, POOL_MIN), POOL_MAX))}
    pool = [c for c in candidates if c.hotel_id in pool_ids]
    unit_ids = sorted({v.unit_id for c in pool for v in c.values if v.feature_code == EVENTS_CODE})
    found = await events.events(unit_ids, trip.date_from.isoformat(), trip.date_to.isoformat()) if unit_ids else {}
    degraded = ["mcp:city"] if len(found) < len(unit_ids) else []
    return [_overlay(c, found, trip) for c in pool], degraded


def _overlay(cand: Candidate, found: dict[str, dict], trip: Trip) -> Candidate:  # type: ignore[type-arg]
    values = []
    for v in cand.values:
        got = found.get(v.unit_id) if v.feature_code == EVENTS_CODE else None
        if got is None:
            values.append(v)
            continue
        details = {
            "trip_dates": trip.label(),
            "events": got["names"],
            "date_from": trip.date_from.isoformat(),
            "date_to": trip.date_to.isoformat(),
        }
        confidence = max(v.confidence, 0.9)
        values.append(replace(v, value=got["count"], details=details, status="known", confidence=confidence))
    return replace(cand, values=tuple(values))
