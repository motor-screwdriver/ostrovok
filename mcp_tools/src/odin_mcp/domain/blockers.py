"""Что именно заслоняет вид: первое здание на линии взгляда из окна фасада.

Веер лучей внутри сектора обзора; для каждого заслонённого луча блокирующая точка — клетка DSM с наибольшим
углом возвышения (она закрывает всё за собой), если это здание (выше земли у фасада больше WALL_MIN_M).
"""

import math
from dataclasses import dataclass

import numpy as np

from odin_mcp.domain.analysis import (
    HALF_VIEW_DEG,
    MAX_RAY_M,
    OPEN_HORIZON_DEG,
    SEA_MAX_M,
    WALL_MIN_M,
    landmark_ray,
)
from odin_mcp.domain.landmarks import Landmark
from odin_mcp.domain.model import Facade, floor_height_m
from odin_mcp.domain.viewshed import BoolArr, Profiles, Surface, cast_rays, horizon_deg, target_visible

FAN_DEG = (-40.0, -20.0, 0.0, 20.0, 40.0)  # веер относительно нормали фасада (сектор ±HALF_VIEW_DEG)
LANDMARK_TAIL_M = 50.0  # как в landmark_fraction: подножие самого ориентира не заслон


@dataclass(frozen=True)
class Blocker:
    """Заслон: азимут луча, расстояние от фасада, высота DSM над уровнем моря (м), координаты UTM."""

    azimuth_deg: float
    distance_m: float
    height_m: float
    x: float
    y: float


def _eye(s: Surface, f: Facade, floor: int) -> float:
    return floor_height_m(s.ground_at(f.x, f.y, f.azimuth), floor)


def pick_floor(floors: tuple[int, ...], from_floor: int | None) -> int | None:
    """Этаж, на котором вид ещё закрыт: ниже from_floor, иначе верхний. С нулевого этажа заслона нет."""
    if from_floor is None:
        return floors[-1] if floors else None
    i = floors.index(from_floor)
    return floors[i - 1] if i > 0 else None


def _collect(
    s: Surface, f: Facade, p: Profiles, az: list[float], floor: int, clear: BoolArr, until: BoolArr | None = None
) -> list[Blocker]:
    if p.dist.size == 0:
        return []
    ground = s.ground_at(f.x, f.y, f.azimuth)
    eye = floor_height_m(ground, floor)
    a = np.where(np.isnan(p.h), -np.inf, (p.h - eye) / p.dist)
    if until is not None:
        a = np.where(until, a, -np.inf)
    # ponytail: «здание» — выше земли у фасада; на склонах дальняя земля тоже сойдёт за стену, DTM это уберёт
    a = np.where(p.h - ground > WALL_MIN_M, a, -np.inf)
    out: list[Blocker] = []
    for i, azimuth in enumerate(az):
        j = int(a[i].argmax())
        if clear[i] or not np.isfinite(a[i, j]):
            continue
        d, rad = float(p.dist[j]), math.radians(azimuth)
        out.append(Blocker(azimuth, d, float(p.h[i, j]), f.x + math.sin(rad) * d, f.y + math.cos(rad) * d))
    return out


def _fan(f: Facade) -> list[float]:
    return [(f.azimuth + a) % 360.0 for a in FAN_DEG if abs(a) <= HALF_VIEW_DEG]


def sea_blockers(s: Surface, f: Facade, floor: int, max_m: float = SEA_MAX_M) -> list[Blocker]:
    az = _fan(f)
    p = cast_rays(s, f.x, f.y, az, min(max_m, MAX_RAY_M))
    clear = target_visible(p, _eye(s, f, floor), p.sea)
    return _collect(s, f, p, az, floor, clear, np.cumsum(p.sea, axis=1) == 0)  # только то, что ближе моря


def sector_blockers(s: Surface, f: Facade, floor: int, start: float, end: float) -> list[Blocker]:
    az = [a for a in _fan(f) if _in_arc(a, start, end)]
    if not az:
        return []
    p = cast_rays(s, f.x, f.y, az, MAX_RAY_M)
    return _collect(s, f, p, az, floor, horizon_deg(p, _eye(s, f, floor)) < OPEN_HORIZON_DEG)


def _in_arc(a: float, start: float, end: float) -> bool:
    return (a - start) % 360.0 <= (end - start) % 360.0 or start == end


def landmark_blockers(
    s: Surface, f: Facade, floor: int, lm: Landmark, lat: float, lon: float, ux: float, uy: float
) -> list[Blocker]:
    ray = landmark_ray(f, lm, lat, lon, ux, uy)
    if ray is None:
        return []
    az, d_f = ray
    p = cast_rays(s, f.x, f.y, [az], max(d_f - LANDMARK_TAIL_M, 0.0))
    return _collect(s, f, p, [az], floor, np.zeros(1, dtype=np.bool_))
