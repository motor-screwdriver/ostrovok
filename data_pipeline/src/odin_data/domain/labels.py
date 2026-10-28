"""Эвристики «скрытой правды» для разметки: простые, независимые от лучей по DSM и от инструментов агентов."""

import hashlib
import math

ORIGINS = ("independent", "same_source", "estimate", "synthetic")
ORIGIN_MEANING = {
    "independent": "метка из источника, которого система не использует: настоящая сверка",
    "same_source": "метка из того же источника, что и значение: проверка чтения данных, не точность",
    "estimate": "геометрическая оценка без людей и без учёта застройки: ориентир",
    "synthetic": "детерминированная синтетика для симулятора отельера: не измерение",
}
# источник метки (label_source) -> происхождение; неизвестный источник считается самым слабым — same_source
ORIGIN_BY_SOURCE = {
    "wikidata_p1101": "independent", "ostrovok_card": "independent",
    "catastro": "same_source", "osm_height": "same_source", "tourism_registry": "same_source",
    "bcn_noise_map_2017": "same_source",
    "estimate_orientation": "estimate", "estimate_straight_line": "estimate",
    "synthetic_for_simulator": "synthetic",
}  # fmt: skip
QUIET_DB = 50.0  # порог quiet_side из catalog/features/quiet_side.yaml (Ln < 50 дБ(A))
WALK_M_PER_MIN = 80.0
DETOUR = 1.3  # пешеходный маршрут длиннее прямой в среднем на 30%
SEA_VIEW_MAX_M = 1500.0
PET_SHARE = 0.45


def origin_of(label_source: str) -> str:
    return ORIGIN_BY_SOURCE.get(label_source, "same_source")


def bearing(dx: float, dy: float) -> float:
    return math.degrees(math.atan2(dx, dy)) % 360


def angle_diff(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def quiet(db_ln: float | None) -> bool | None:
    return None if db_ln is None else db_ln < QUIET_DB


def walk_minutes(distance_m: float) -> int:
    return max(1, round(distance_m * DETOUR / WALK_M_PER_MIN))


def sea_view_guess(facade_az: float, sea_bearing: float, sea_dist_m: float) -> bool:
    """Фасад смотрит в сторону ближайшего моря (±60°) и море ближе 1,5 км. Без учёта застройки — нужен глаз человека."""
    return sea_dist_m <= SEA_VIEW_MAX_M and angle_diff(facade_az, sea_bearing) <= 60


def sunset_guess(facade_az: float) -> bool:
    """Закат в Барселоне — между ~245° (зимой) и ~300° (летом): фасад в пределах ±60° от запада."""
    return angle_diff(facade_az, 272) <= 60


def pets_synthetic(hotel_key: str) -> bool:
    """Детерминированная «правда» для симулятора отельера (не из реальных данных)."""
    return int(hashlib.sha1(f"pets:{hotel_key}".encode()).hexdigest()[:6], 16) / 0xFFFFFF < PET_SHARE
