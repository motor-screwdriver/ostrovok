"""Подходит ли юнит под ограничение запроса «с 5 этажа, западная сторона» (UnitFilter)."""

from odin_api.domain.models import UnitFilter, UnitValue


def _view_floor(v: UnitValue) -> int:
    """С какого этажа значение вообще верно (details.from_floor: «закат виден с 7-го»)."""
    f = v.details.get("from_floor")
    return f if isinstance(f, int) and not isinstance(f, bool) else 0


def unit_fit(v: UnitValue, uf: UnitFilter | None) -> tuple[bool, int | None]:
    """→ (подходит, этаж, с которого подходит — только если гость просил нижнюю границу).

    Фильтр относится к юнитам ниже уровня отеля; значения уровня отеля он не трогает. Сторона юнита неизвестна —
    не подходит. Этаж: нужен хотя бы один этаж между границами гостя, этажами юнита и этажом,
    с которого верно значение."""
    if uf is None or v.level == "hotel":
        return True, None
    if uf.sides and v.facade_side not in uf.sides:
        return False, None
    start = max(uf.floor_from or 0, v.floor_from or 0, _view_floor(v))
    ceilings = [x for x in (uf.floor_to, v.floor_to) if x is not None]
    if ceilings and start > min(ceilings):
        return False, None
    return True, start if uf.floor_from is not None else None
