"""Предупреждения «Что стоит знать» прямо в выдаче: известные признаки дискомфорта.

Каталог помечает их `attention: true` (стройка, шум квартала, толпы). Гость о них не спрашивал —
а мы знаем и честно предупреждаем в карточке, не только на экране отеля.
"""

from odin_api.application.ports import Json
from odin_api.application.scenario_parts import cell_of
from odin_api.domain.compare import CellIn, best_cells
from odin_api.domain.models import CatalogEntry, Condition, Ranked
from odin_api.domain.scoring import compare

MAX_WARNINGS = 3


def attention_codes(entries: dict[str, CatalogEntry]) -> list[str]:
    return sorted(code for code, e in entries.items() if e.attention)


def attention_warnings(
    views: list[Json], ranked: list[Ranked], entries: dict[str, CatalogEntry]
) -> dict[str, list[Json]]:
    """hotel_id → до трёх известных признаков дискомфорта со заметным значением."""
    codes = set(attention_codes(entries))
    if not codes:
        return {}
    best = best_cells([cell_of(v) for v in views])
    titles = {v["feature_code"]: v["title"] for v in views}
    out: dict[str, list[Json]] = {}
    for r in ranked:
        warns = [
            {"feature_code": code, "title": titles.get(code, code)}
            for code in sorted(codes)
            if _noticeable(best.get((r.hotel_id, code)), entries[code])
        ]
        if warns:
            out[r.hotel_id] = warns[:MAX_WARNINGS]  # ponytail: дальше трёх — экран отеля, не карточка
    return out


def _noticeable(cell: CellIn | None, entry: CatalogEntry) -> bool:
    """Заметно = не дотягивает до планки комфорта гостя из каталога (default_op/default_value).

    «Стройка рядом» при lte 0 спокойна только с нулём; шум до 45 дБ — не предупреждение.
    """
    if cell is None or cell.status not in ("known", "stale"):
        return False
    calm = compare(Condition(feature_code=entry.code, op=entry.default_op, value=entry.default_value), cell.value)
    return calm is False
