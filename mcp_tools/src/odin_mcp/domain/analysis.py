"""Расчёты видимости для одного фасада поверх viewshed: доли цели по этажам, закат/рассвет, открытость неба."""

import math
from dataclasses import dataclass

import numpy as np

from odin_mcp.domain.footprint import Ring, inside_rings
from odin_mcp.domain.geometry import arc_azimuths, in_sector, sector_azimuths
from odin_mcp.domain.landmarks import Landmark
from odin_mcp.domain.model import Facade, floor_height_m
from odin_mcp.domain.viewshed import Profiles, Surface, cast_rays, horizon_deg, landmark_fraction, target_visible

HALF_VIEW_DEG = 60.0  # сектор обзора ±60° от нормали фасада
MAX_RAY_M = 5000.0
# Вода дальше 2.5 км — тонкая серая полоска (с 4.4 км «море» видели из Ibis Meridiana, это не вид на море):
# с отелей Барселонеты/Diagonal Mar/W море в 100–600 м, а Casa Camper (Раваль, ~1.8 км по DSM) остаётся ниже порога 5%.
SEA_MAX_M = 2500.0
OPEN_HORIZON_DEG = 2.0  # препятствия ниже 2° над горизонтом закат не закрывают
SKY_RAY_M = 300.0  # для открытости неба важна застройка рядом, а не горы за 5 км
KM_PER_DEG = 111_320.0
WALL_MIN_M = 3.0  # выше — стена (а не тротуар/машины)
FACE_DEPTH_M = 8.0  # высота здания напротив — по его лицевой полосе, а не по самому высокому корпусу в глубине


@dataclass(frozen=True)
class SunRow:
    month: int
    azimuth_deg: float
    from_floor: int | None
    over_sea: bool


def _eye(s: Surface, f: Facade, floor: int) -> float:
    return floor_height_m(s.ground_at(f.x, f.y, f.azimuth), floor)


def sea_shares(s: Surface, f: Facade, floors: tuple[int, ...], max_m: float = SEA_MAX_M) -> list[float]:
    """Доля лучей сектора, где видно море не дальше max_m (далёкая полоска воды — не «вид на море»)."""
    p = cast_rays(s, f.x, f.y, sector_azimuths(f.azimuth, HALF_VIEW_DEG), min(max_m, MAX_RAY_M))
    return [float(target_visible(p, _eye(s, f, fl), p.sea).mean()) for fl in floors]


def sector_shares(s: Surface, f: Facade, floors: tuple[int, ...], start: float, end: float) -> list[float]:
    """Доля лучей сектора [start, end] ∩ сектор обзора фасада, у которых горизонт открыт (небо/даль без препятствий)."""
    az = [a for a in arc_azimuths(start, end) if in_sector(a, f.azimuth, HALF_VIEW_DEG)]
    if not az:
        return [0.0] * len(floors)
    p = cast_rays(s, f.x, f.y, az, MAX_RAY_M)
    return [float((horizon_deg(p, _eye(s, f, fl)) < OPEN_HORIZON_DEG).mean()) for fl in floors]


def landmark_ray(f: Facade, lm: Landmark, lat: float, lon: float, ux: float, uy: float) -> tuple[float, float] | None:
    """(азимут, расстояние от фасада) луча на ориентир; None — дальше MAX_RAY_M или вне сектора обзора фасада.

    # ponytail: положение ориентира — по плоской аппроксимации от точки отеля (ошибка < 40 м на 5 км,
    # из-за сближения меридианов UTM ~0.5°); апгрейд — pyproj.
    """
    dx = (lm.lon - lon) * KM_PER_DEG * math.cos(math.radians(lat))
    dy = (lm.lat - lat) * KM_PER_DEG
    bearing = math.degrees(math.atan2(dx, dy)) % 360.0
    if math.hypot(dx, dy) > MAX_RAY_M or not in_sector(bearing, f.azimuth, HALF_VIEW_DEG):
        return None
    lx, ly = ux + dx, uy + dy
    return math.degrees(math.atan2(lx - f.x, ly - f.y)) % 360.0, math.hypot(lx - f.x, ly - f.y)


def landmark_shares(
    s: Surface, f: Facade, floors: tuple[int, ...], lm: Landmark, lat: float, lon: float, ux: float, uy: float
) -> list[float]:
    """Видимая доля ориентира по высоте. Ориентир вне сектора обзора фасада — 0."""
    ray = landmark_ray(f, lm, lat, lon, ux, uy)
    if ray is None:
        return [0.0] * len(floors)
    az, d_f = ray
    p = cast_rays(s, f.x, f.y, [az], d_f)
    return [landmark_fraction(p, _eye(s, f, fl), d_f, lm.top_m, lm.base_m) for fl in floors]


def sun_rows(s: Surface, f: Facade, floors: tuple[int, ...], azimuths: dict[int, float]) -> list[SunRow]:
    rows: list[SunRow] = []
    for month, az in sorted(azimuths.items()):
        if not in_sector(az, f.azimuth, HALF_VIEW_DEG):
            rows.append(SunRow(month, round(az, 1), None, False))
            continue
        p = cast_rays(s, f.x, f.y, [az], MAX_RAY_M)
        first = next((fl for fl in floors if horizon_deg(p, _eye(s, f, fl))[0] < OPEN_HORIZON_DEG), None)
        # над морем — если с верхнего этажа (меньше всего помех) луч этого азимута доходит до моря
        over_sea = first is not None and bool(target_visible(p, _eye(s, f, floors[-1]), p.sea)[0])
        rows.append(SunRow(month, round(az, 1), first, over_sea))
    return rows


def _mask_own(p: Profiles, f: Facade, azimuths: list[float], own: list[Ring] | None) -> Profiles:
    """Убирает из профилей лучей клетки внутри собственного здания: свои стены не «улица напротив»."""
    if not own:
        return p
    az = np.radians(np.asarray(azimuths, dtype=np.float64))[:, None]
    mine = inside_rings(f.x + np.sin(az) * p.dist, f.y + np.cos(az) * p.dist, own)
    return Profiles(dist=p.dist, h=np.where(mine, np.nan, p.h), sea=p.sea)


def openness(s: Surface, f: Facade, floor: int, own: list[Ring] | None = None) -> tuple[float, float]:
    """(sky_view_factor, canyon_ratio) для окон фасада. Собственный футпринт (own) в расчёт не входит.

    SVF = 1 − среднее sin²(угол горизонта) по азимутам полусферы перед фасадом (нормаль ± 90°, шаг 10°): небо за
    спиной — это сам отель. canyon_ratio — высота здания напротив / ширина улицы вдоль нормали; 0, если напротив ничего.
    """
    eye = _eye(s, f, floor)
    sweep = [(f.azimuth + a) % 360.0 for a in range(-90, 91, 10)]
    p = _mask_own(cast_rays(s, f.x, f.y, sweep, SKY_RAY_M), f, sweep, own)
    elev = np.radians(np.maximum(horizon_deg(p, eye), 0.0))
    svf = float(1.0 - np.mean(np.sin(elev) ** 2))
    n = _mask_own(cast_rays(s, f.x, f.y, [f.azimuth], SKY_RAY_M), f, [f.azimuth], own)
    ground = s.ground_at(f.x, f.y, f.azimuth)
    above = np.where(np.isnan(n.h[0]), -np.inf, n.h[0] - ground)
    open_at = int(np.argmax(above <= WALL_MIN_M))  # улица начинается там, где кончается стена самого отеля
    walls = np.flatnonzero(above[open_at:] > WALL_MIN_M) + open_at
    if above[open_at] > WALL_MIN_M or walls.size == 0:
        return round(svf, 3), 0.0
    width = float(n.dist[walls[0]])
    height = float(above[walls[0] : walls[0] + int(FACE_DEPTH_M / max(s.res, 1.0)) + 1].max())
    return round(svf, 3), round(height / width, 2)
