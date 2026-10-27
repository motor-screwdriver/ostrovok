"""Номера отеля: этаж из номера и значение фасада, которое наследует номер с учётом этажа.

Этаж по номеру — европейская нумерация: «501» — 5-й этаж, «1205» — 12-й; одна-две цифры — этаж неизвестен.
Этажи считаются от земли с нуля, как в view.visibility (from_floor): «501» — пять этажей над землёй.
"""

from typing import Any

ROOM_PREFIX = "номер "


def room_floor(label: str) -> int | None:
    number = label.removeprefix(ROOM_PREFIX).strip()
    if not number.isdigit() or len(number) not in (3, 4):
        return None
    return int(number[:-2])


def room_unit(number: str) -> dict[str, Any]:
    """Поля юнита-номера: метка «номер 501» и этаж (floor_from = floor_to), если он понятен из номера."""
    floor = room_floor(number)
    return {"label": ROOM_PREFIX + number, "floor_from": floor, "floor_to": floor}


def room_value(value: Any, details: dict[str, Any], floor: int | None) -> tuple[Any, dict[str, Any]]:
    """Вид фасада «с 5-го этажа» не достаётся номеру 301: значение true с from_floor выше этажа номера → false."""
    if floor is None:
        return value, details
    from_floor = details.get("from_floor")
    out = {**details, "room_floor": floor}
    if value is True and isinstance(from_floor, int) and not isinstance(from_floor, bool) and floor < from_floor:
        return False, {**out, "below_from_floor": True}
    return value, out
