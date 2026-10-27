"""Сравнение отелей: по каждому признаку одна ячейка на отель (лучший юнит) и подсветка различий."""

import json
from dataclasses import dataclass, field
from typing import Any

from odin_api.domain.models import Scalar
from odin_api.domain.rooms import compress, room_number

# «известное» важнее устаревшего, конфликт и неизвестное — в конце
_STATUS_RANK = {"known": 3, "stale": 2, "conflict": 1, "unknown": 0}


@dataclass(frozen=True)
class CellIn:
    hotel_id: str
    feature_code: str
    title: str
    value_unit: str | None
    value: Scalar
    details: dict[str, Any] = field(default_factory=dict)
    status: str = "unknown"
    confidence: float = 0.0
    unit_label: str | None = None
    higher_is_better: bool | None = None


def _preference(c: CellIn) -> float:
    """Чем лучше значение для гостя, тем больше: true для «хорошего» признака, больше/меньше для чисел.

    Контекста запроса в сравнении нет, поэтому показываем лучший юнит отеля по значению (с подписью фасада),
    а не самый «уверенный»: у отеля с тихим и шумным фасадом сравнение не должно прятать тихий."""
    v = c.value
    if isinstance(v, bool):
        return float(v is (c.higher_is_better is not False))
    if isinstance(v, int | float) and c.higher_is_better is not None:
        return float(v) if c.higher_is_better else -float(v)
    return 0.0


def _best(cells: list[CellIn]) -> CellIn:
    return max(cells, key=lambda c: (_STATUS_RANK.get(c.status, 0), _preference(c), c.confidence, c.unit_label or ""))


def best_cells(cells: list[CellIn]) -> dict[tuple[str, str], CellIn]:
    """Лучший юнит на пару (отель, признак): тот же выбор, что показывает сравнение."""
    grouped: dict[tuple[str, str], list[CellIn]] = {}
    for c in cells:
        grouped.setdefault((c.hotel_id, c.feature_code), []).append(c)
    return {k: _best(v) for k, v in grouped.items()}


def _units(cells: list[CellIn]) -> dict[str, int]:
    """Сводка по юнитам булева признака («2 из 4 сторон»), как на экране отеля; для одного юнита — пусто."""
    if len(cells) < 2 or not all(isinstance(c.value, bool) or c.value is None for c in cells):
        return {}
    return {"units_total": len(cells), "units_positive": sum(1 for c in cells if c.value is True)}


def _cell(c: CellIn | None, hotel_id: str, units: dict[str, Any] | None = None) -> dict[str, Any]:
    if c is None:
        return {
            "hotel_id": hotel_id,
            "value": None,
            "details": {},
            "status": "unknown",
            "confidence": 0.0,
            "unit_label": None,
        }
    return {
        "hotel_id": hotel_id,
        "value": c.value,
        "details": c.details,
        "status": c.status,
        "confidence": c.confidence,
        "unit_label": c.unit_label,
        **(units or {}),
    }


def _rooms(cells: list[CellIn]) -> dict[str, Any]:
    """Булев признак у номеров: «номера 501–510 из 20» — сравнение по номерам, а не только по сторонам здания."""
    if not cells or not all(isinstance(c.value, bool) or c.value is None for c in cells):
        return {}
    positive = [n for c in cells if c.value is True and (n := room_number(c.unit_label))]
    return {"rooms_total": len(cells), "rooms_positive": compress(positive)}


def _hotel_cell(cs: list[CellIn], hotel_id: str) -> dict[str, Any]:
    """Ячейка отеля: лучший юнит среди отеля и фасадов (номера — только если других нет) + сводка по номерам."""
    rooms = [c for c in cs if room_number(c.unit_label)]
    others = [c for c in cs if not room_number(c.unit_label)]
    best = _best(others or rooms) if cs else None
    return _cell(best, hotel_id, {**_units(others), **_rooms(rooms)})


def _differs(cells: list[dict[str, Any]]) -> bool:
    values = {json.dumps(c["value"], sort_keys=True) for c in cells}
    statuses = {c["status"] for c in cells}
    return len(values) > 1 or len(statuses) > 1


def compare_rows(hotel_ids: list[str], cells: list[CellIn]) -> list[dict[str, Any]]:
    """Строки таблицы: сначала различающиеся признаки, затем по названию."""
    by_feature: dict[str, list[CellIn]] = {}
    for c in cells:
        by_feature.setdefault(c.feature_code, []).append(c)
    rows = []
    for code, group in by_feature.items():
        per_hotel = {h: [c for c in group if c.hotel_id == h] for h in hotel_ids}
        row_cells = [_hotel_cell(cs, h) for h, cs in per_hotel.items()]
        rows.append(
            {
                "feature_code": code,
                "title": group[0].title,
                "value_unit": group[0].value_unit,
                "differs": _differs(row_cells),
                "cells": row_cells,
            }
        )
    return sorted(rows, key=lambda r: (not r["differs"], r["title"].casefold(), r["feature_code"]))
