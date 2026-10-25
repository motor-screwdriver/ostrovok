"""Сериализация ранжированных результатов в ответ поиска."""

from typing import Any

from odin_api.application.search_progress import match_view
from odin_api.domain.models import CatalogEntry, Ranked


def result_views(
    ranked: list[Ranked],
    summaries: dict[str, dict[str, Any]],
    entries: dict[str, CatalogEntry],
    states: dict[str, dict[str, Any]],
    explanations: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    return [
        {
            "hotel": summaries[result.hotel_id],
            "score": result.score,
            "matched_count": result.matched_count,
            "total_conditions": result.total_conditions,
            "independently_verified_count": result.independently_verified_count,
            "matches": [
                match_view(match, entries, states.get(f"{result.hotel_id}/{match.feature_code}", {}))
                for match in result.matches
            ],
            "explanation": explanation,
        }
        for result, explanation in zip(ranked, explanations, strict=True)
        if result.hotel_id in summaries
    ]
