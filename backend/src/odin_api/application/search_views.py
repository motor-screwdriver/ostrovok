"""Сериализация ранжированных результатов в ответ поиска."""

from typing import Any

from odin_api.application.ports import Json
from odin_api.application.search_progress import match_view
from odin_api.domain.models import CatalogEntry, Ranked


def result_views(
    ranked: list[Ranked],
    summaries: dict[str, dict[str, Any]],
    entries: dict[str, CatalogEntry],
    states: dict[str, dict[str, Any]],
    explanations: list[dict[str, Any]],
    *,
    parts: dict[tuple[str, str], list[Json]] | None = None,
    attention: dict[str, list[Json]] | None = None,
) -> list[dict[str, Any]]:
    parts = parts or {}
    attention = attention or {}
    return [
        {
            "hotel": summaries[result.hotel_id],
            "score": result.score,
            "matched_count": result.matched_count,
            "total_conditions": result.total_conditions,
            "independently_verified_count": result.independently_verified_count,
            "matches": [
                match_view(
                    match,
                    entries,
                    states.get(f"{result.hotel_id}/{match.feature_code}", {}),
                    parts.get((result.hotel_id, match.feature_code)),
                )
                for match in result.matches
            ],
            "explanation": explanation,
            "attention": attention.get(result.hotel_id, []),
            **({"rooms": result.rooms} if result.rooms else {}),
        }
        for result, explanation in zip(ranked, explanations, strict=True)
        if result.hotel_id in summaries
    ]
