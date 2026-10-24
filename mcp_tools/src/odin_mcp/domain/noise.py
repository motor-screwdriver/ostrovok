"""Правила шума: порог «тихо» и оценка уровня по OSM без официальной карты."""

import math

QUIET_NIGHT_DB = 50.0  # Ln, ночь
QUIET_DAY_DB = 55.0  # Lden / Ld / Le
MAJOR_ROAD_DB_AT_10M = {"motorway": 72.0, "trunk": 69.0, "primary": 66.0, "secondary": 61.0}
RAILWAY_DB_AT_10M = 63.0
BACKGROUND_DB = 42.0
BAR_DB_EACH, BAR_DB_MAX = 1.5, 8.0
SHIELDED_BY_BUILDING_DB = 10.0


def is_quiet(db: float, period: str) -> bool:
    return db < (QUIET_NIGHT_DB if period == "ln" else QUIET_DAY_DB)


def _line_source(level_at_10m: float, distance_m: float) -> float:
    """Линейный источник: −3 дБ на удвоение расстояния от 10 м."""
    return level_at_10m - 10.0 * math.log10(max(distance_m, 10.0) / 10.0)


def proxy_db(
    road_class: str | None,
    road_m: float | None,
    road_behind: bool,
    railway_m: float | None,
    bars_100m: int,
) -> float:
    """Ночной уровень (Ln) по прокси-признакам OSM, дБ(A).

    # ponytail: эвристика без моделирования распространения: уровень у ближайшей магистрали на 10 м
    # по классу дороги, −3 дБ на удвоение расстояния, −10 дБ если дорога за зданием (фасад смотрит в
    # другую сторону), ж/д так же; бары/клубы в 100 м — +1.5 дБ за каждый, не больше +8 дБ;
    # всё складывается энергетически с фоном 42 дБ. Апгрейд — CNOSSOS-EU по графу улиц и трафику.
    """
    levels = [BACKGROUND_DB]
    if road_class in MAJOR_ROAD_DB_AT_10M and road_m is not None:
        lvl = _line_source(MAJOR_ROAD_DB_AT_10M[road_class], road_m)
        levels.append(lvl - SHIELDED_BY_BUILDING_DB if road_behind else lvl)
    if railway_m is not None:
        levels.append(_line_source(RAILWAY_DB_AT_10M, railway_m))
    total = 10.0 * math.log10(sum(10 ** (lvl / 10.0) for lvl in levels))
    return round(total + min(BAR_DB_MAX, BAR_DB_EACH * max(bars_100m, 0)), 1)
