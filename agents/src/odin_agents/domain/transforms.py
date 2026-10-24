"""Маленький детерминированный набор: путь в ответе инструмента, преобразования, бэкофф, «изменилось ли»."""

import math
import re
from typing import Any

from odin_agents.domain.fold import Folded, Scalar, is_number, same_value

OSM_YES = {"yes", "designated", "permissive", "leashed", "unleashed", "outside", "inside", "true", "1"}
OSM_NO = {"no", "false", "0"}
_TRANSFORM = re.compile(r"^(osm_yesno|num|not|mean|(lte|gte):(-?\d+(?:\.\d+)?)|eq:(.+))$")


def get_path(data: Any, path: str) -> Any:
    """«result.tags.dog» → значение или None, если пути нет.

    Для списков: индекс («result.months.6.temp_c») или «*» — значения поля у всех элементов
    («result.months.*.temp_c» → список; элементы без поля пропускаются)."""
    if not path:
        return None
    return _walk(data, path.split("."))


def _walk(cur: Any, keys: list[str]) -> Any:
    for i, key in enumerate(keys):
        if isinstance(cur, list) and key == "*":
            rest = [_walk(item, keys[i + 1 :]) for item in cur]
            return [r for r in rest if r is not None] or None
        if isinstance(cur, list) and key.isdigit():
            cur = cur[int(key)] if int(key) < len(cur) else None
        elif isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return None
    return cur


def to_scalar(value: Any) -> Scalar:
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value if isinstance(value, bool | int | float | str) else None


def is_known_transform(name: str) -> bool:
    return bool(_TRANSFORM.match(name))


def _num_cmp(op: str, value: Any, limit: float) -> bool | None:
    if not is_number(value):
        return None
    return float(value) <= limit if op == "lte" else float(value) >= limit


def apply_transform(name: str | None, value: Any) -> Scalar:
    if name is None:
        return to_scalar(value)
    m = _TRANSFORM.match(name)
    if not m:
        raise ValueError(f"неизвестный transform: {name}")
    if value is None:
        return None
    if name == "mean":  # среднее списка чисел («result.months.*.temp_c»)
        nums = [float(v) for v in value if is_number(v)] if isinstance(value, list) else []
        return round(sum(nums) / len(nums), 1) if nums else None
    if name in ("osm_yesno", "num", "not"):
        return _simple(name, value)
    if m.group(2):
        return _num_cmp(m.group(2), value, float(m.group(3)))
    return str(value).strip().lower() == m.group(4).strip().lower()


def _simple(name: str, value: Any) -> Scalar:
    if name == "osm_yesno":
        low = str(value).strip().lower()
        return True if low in OSM_YES else False if low in OSM_NO else None
    if name == "num":  # «4», «4 estrellas», «12,5» → число
        found = re.search(r"-?\d+(?:[.,]\d+)?", str(value))
        return float(found.group().replace(",", ".")) if found else None
    return (not value) if isinstance(value, bool) else None


def backoff_seconds(attempts: int, jitter: float) -> float:
    """5 с … 10 мин по экспоненте; jitter ∈ [0, 1) даёт ±20%."""
    base: float = min(600.0, 5.0 * 2.0 ** max(0, attempts - 1))
    return base * (0.8 + 0.4 * jitter)


def value_changed(prev: tuple[Scalar, str] | None, new: Folded) -> bool:
    """Пишем историю и повышаем version, если изменилось значение или статус."""
    if prev is None:
        return True
    value, status = prev
    return not same_value(value, new.value) or status != new.status
