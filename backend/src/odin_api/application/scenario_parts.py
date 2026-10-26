"""Сценарии (составные признаки): статусы их частей по отелям выдачи.

Каталог объявляет сценарий как `group: composite` + `composite_of: [коды частей]`.
Поиск показывает не только итог сценария, но и чем он собран у конкретного отеля:
«Романтика: закат ✓, море ✗, тихая сторона ✓».
"""

from odin_api.application.ports import Json
from odin_api.domain.compare import CellIn, best_cells
from odin_api.domain.models import CatalogEntry, Ranked


def part_codes(ranked: list[Ranked], entries: dict[str, CatalogEntry]) -> list[str]:
    """Коды частей сценариев из запроса — для точечной догрузки значений вместо всех признаков."""
    codes: set[str] = set()
    for r in ranked:
        for m in r.matches:
            entry = entries.get(m.feature_code)
            if entry:
                codes.update(entry.composite_of)
    return sorted(codes)


def scenario_index(
    views: list[Json], ranked: list[Ranked], entries: dict[str, CatalogEntry]
) -> dict[tuple[str, str], list[Json]]:
    """(hotel_id, код сценария) → части в порядке каталога, каждая с лучшим юнитом отеля."""
    best = best_cells([cell_of(v) for v in views])
    titles = {v["feature_code"]: v["title"] for v in views}
    index: dict[tuple[str, str], list[Json]] = {}
    for r in ranked:
        for m in r.matches:
            entry = entries.get(m.feature_code)
            if not entry or not entry.composite_of:
                continue
            index[(r.hotel_id, m.feature_code)] = [
                _part(code, titles.get(code, code), best.get((r.hotel_id, code))) for code in entry.composite_of
            ]
    return index


def cell_of(v: Json) -> CellIn:
    return CellIn(
        hotel_id=v["hotel_id"],
        feature_code=v["feature_code"],
        title=v["title"],
        value_unit=v.get("value_unit"),
        value=v.get("value"),
        details=v.get("details") or {},
        status=v["status"],
        confidence=v["confidence"],
        unit_label=v.get("unit_label"),
        higher_is_better=v.get("higher_is_better"),
    )


def _part(code: str, title: str, cell: CellIn | None) -> Json:
    if cell is None:
        return {
            "feature_code": code,
            "title": title,
            "status": "unknown",
            "value": None,
            "confidence": 0.0,
            "unit_label": None,
        }
    return {
        "feature_code": code,
        "title": title,
        "status": cell.status,
        "value": cell.value,
        "confidence": cell.confidence,
        "unit_label": cell.unit_label,
    }
