"""Этажность отеля: Catastro хранит этажи по частям участка, а берём максимум по всем частям участка.

Если на участке есть башня другого здания (Hilton Diagonal Mar делит участок с офисной башней на 25 этажей),
максимум по участку завышен. Поправку принимаем только когда ДВА независимых источника согласны:
части Catastro рядом с отелем и этажность OSM ближайших зданий (building:levels).
"""

NEAR_M = 80.0  # радиус «частей рядом с отелем»
AGREE = 2  # допуск совпадения этажей между источниками
MIN_GAP = 6  # участок завышен минимум на столько этажей и в 1.5 раза


def reconcile_floors(parcel: int | None, near: int | None, osm_levels: list[int]) -> int | None:
    if parcel is None or near is None or near <= 0:
        return parcel
    inflated = parcel >= near + MIN_GAP and parcel >= 1.5 * near
    near_ok = any(abs(lv - near) <= AGREE for lv in osm_levels)
    parcel_ok = any(abs(lv - parcel) <= AGREE for lv in osm_levels)
    return near if inflated and near_ok and not parcel_ok else parcel
