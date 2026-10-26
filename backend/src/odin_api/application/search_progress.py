"""Presentation of stored knowledge and independently running research."""

from odin_api.application.ports import Json
from odin_api.domain.models import CatalogEntry, Match


def match_view(
    m: Match,
    entries: dict[str, CatalogEntry],
    research: Json,
    parts: list[Json] | None = None,
) -> Json:
    entry = entries.get(m.feature_code)
    view: Json = {
        "feature_code": m.feature_code,
        "title": entry.title if entry else m.feature_code,
        "status": m.status,
        "required": m.required,
        "value": m.value,
        "details": {
            **m.details,
            "research_status": _research_status(m, research),
            "research_active": research.get("active", False),
        },
        "unit": entry.unit if entry else None,
        "confidence": m.confidence,
        "unit_id": m.unit_id,
        "unit_label": m.unit_label,
        "observation_ids": list(m.observation_ids),
    }
    if entry and entry.composite_of:
        view["parts"] = parts or []
    return view


def _research_status(match: Match, research: Json) -> str:
    if match.status == "conflict":
        return "conflict"
    if match.details.get("knowledge_status") == "stale":
        return "stale"
    if match.details.get("verification_status") == "hotelier_attested":
        return "hotelier_attested"
    if match.status in {"match", "mismatch"} and match.observation_ids:
        return "confirmed"
    return str(research.get("state", "no_data"))
