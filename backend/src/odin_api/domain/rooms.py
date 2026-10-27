"""Номера отеля в поиске и сравнении: какие номера подходят под условия (номер наследует значение своего фасада).

Юниты-номера появляются после ответа отельера «какие номера куда выходят» (агенты, room_sync). Лучший юнит условия
по-прежнему выбирается среди фасадов и отеля; номера дают отдельную сводку «подходят номера 501–510».
"""

import re
from collections.abc import Callable, Iterable, Sequence
from typing import Any

from odin_api.domain.models import Condition, MatchStatus, UnitValue

ROOM_LABEL = re.compile(r"^номер (\d{1,5})\b")


def room_number(label: str | None) -> str | None:
    m = ROOM_LABEL.match(label or "")
    return m.group(1) if m else None


def compress(numbers: Iterable[str]) -> str:
    """«501, 502, 503, 601» → «501–503, 601»: подряд идущие номера сворачиваются в диапазон."""
    ns = sorted({int(n) for n in numbers})
    parts: list[str] = []
    start = prev = None
    for n in [*ns, None]:
        if start is not None and prev is not None and (n is None or n != prev + 1):
            parts.append(str(start) if start == prev else f"{start}–{prev}")
            start = None
        if n is not None and start is None:
            start = n
        prev = n
    return ", ".join(parts)


def split_rooms(values: Sequence[UnitValue]) -> tuple[list[UnitValue], list[UnitValue]]:
    """(значения отеля и фасадов, значения номеров)."""
    return [v for v in values if v.level != "room"], [v for v in values if v.level == "room"]


def room_summary(
    pairs: Sequence[tuple[Condition, bool]],
    rooms: Sequence[UnitValue],
    evaluate: Callable[[Condition, UnitValue], MatchStatus],
) -> dict[str, Any] | None:
    """Номера, где выполнены все обязательные условия, которые у номеров вообще есть; None — сводки нет.

    Номер без значения по такому условию не подходит (неизвестно — не «да»)."""
    codes = {v.feature_code for v in rooms}
    conds = [c for c, required in pairs if required and c.feature_code in codes]
    by_room: dict[str, dict[str, UnitValue]] = {}
    for v in rooms:
        if (n := room_number(v.label)) is not None:
            by_room.setdefault(n, {})[v.feature_code] = v
    if not conds or not by_room:
        return None
    fits = [
        n for n, vals in by_room.items() if all(c.feature_code in vals and evaluate(c, vals[c.feature_code]) == "match"
                                                for c in conds)
    ]  # fmt: skip
    return {"rooms": compress(fits), "count": len(fits), "total": len(by_room)}


MAX_SIDE_ROOMS = 300  # больше на одну сторону — скорее опечатка в диапазоне («101–1010»), чем отель
_PART = re.compile(r"^(\d{1,4})(?:\s*[-–—]\s*(\d{1,4}))?$")


def parse_room_ranges(text: str) -> str | None:
    """«501-510, 601–612; 701» → «501–510, 601–612, 701»; непонятная часть или > 300 номеров — None.

    Тот же разбор делает воркер (agents rooms_form): backend отказывает сразу, а не через упавшую задачу."""
    total, norm = 0, []
    for part in filter(None, (p.strip() for p in re.split(r"[,;\n]+", text))):
        m = _PART.match(part)
        a, b = (int(m.group(1)), int(m.group(2) or m.group(1))) if m else (1, 0)
        if b < a:
            return None
        total += b - a + 1
        norm.append(f"{a}–{b}" if b > a else str(a))
    return ", ".join(norm) if norm and total <= MAX_SIDE_ROOMS else None
