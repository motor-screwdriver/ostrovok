"""Видимость по лучам на цифровой модели поверхности (DSM).

Луч идёт из точки фасада по азимуту с шагом max(разрешение, 1 м). Для глаза на высоте z угол
возвышения каждой точки луча — (h - z) / d (тангенс). Цель в точке i видна, если её угол не меньше
максимума углов всех точек ближе неё (их никто не заслоняет). nodata (NaN) и точки за краем растра не
заслоняют и не считаются целью; морские пиксели без высоты считаются уровнем моря (0 м).
"""

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArr = NDArray[np.float64]
BoolArr = NDArray[np.bool_]
_EPS = 1e-12


@dataclass(frozen=True)
class Surface:
    """Растр высот поверхности в EPSG:25831: квадратный пиксель res, (x0, y0) — левый верхний угол."""

    heights: NDArray[np.floating]
    x0: float
    y0: float
    res: float
    sea: NDArray[np.bool_] | None = None  # маска моря на той же сетке
    ground: NDArray[np.floating] | None = None  # необязательная модель рельефа (DTM) на той же сетке

    def _index(self, xs: FloatArr, ys: FloatArr) -> tuple[NDArray[np.intp], NDArray[np.intp], BoolArr]:
        cols = np.floor((xs - self.x0) / self.res).astype(np.intp)
        rows = np.floor((self.y0 - ys) / self.res).astype(np.intp)
        n_rows, n_cols = self.heights.shape
        inside = (rows >= 0) & (rows < n_rows) & (cols >= 0) & (cols < n_cols)
        return np.where(inside, rows, 0), np.where(inside, cols, 0), inside

    def sample(self, xs: FloatArr, ys: FloatArr) -> tuple[FloatArr, BoolArr]:
        rows, cols, inside = self._index(xs, ys)
        h = np.where(inside, self.heights[rows, cols].astype(np.float64), np.nan)
        sea = inside & self.sea[rows, cols] if self.sea is not None else np.zeros(h.shape, dtype=np.bool_)
        return h, sea

    def contains(self, x: float, y: float) -> bool:
        _, _, inside = self._index(np.array([x]), np.array([y]))
        return bool(inside[0])

    def ground_at(self, x: float, y: float, normal_az: float) -> float:
        """Высота земли у фасада: DTM в точке, иначе минимум DSM в 1–6 м перед фасадом (улица), иначе 0."""
        if self.ground is not None:
            rows, cols, inside = self._index(np.array([x]), np.array([y]))
            g = float(self.ground[rows[0], cols[0]]) if inside[0] else math.nan
            if not math.isnan(g):
                return g
        d = np.arange(1.0, 6.5, 0.5)
        a = math.radians(normal_az)
        h, sea = self.sample(x + math.sin(a) * d, y + math.cos(a) * d)
        h = np.where(sea & np.isnan(h), 0.0, h)
        return float(np.nanmin(h)) if not np.all(np.isnan(h)) else 0.0


@dataclass(frozen=True)
class Profiles:
    dist: FloatArr  # (n_d,)
    h: FloatArr  # (n_az, n_d), NaN = нет данных
    sea: BoolArr  # (n_az, n_d)


def cast_rays(
    s: Surface, x: float, y: float, azimuths: list[float], max_dist: float = 5000.0, min_dist: float = 2.0
) -> Profiles:
    step = max(s.res, 1.0)
    dist = np.arange(min_dist, max_dist + _EPS, step, dtype=np.float64)
    az = np.radians(np.asarray(azimuths, dtype=np.float64))[:, None]
    h, sea = s.sample(x + np.sin(az) * dist, y + np.cos(az) * dist)
    return Profiles(dist=dist, h=np.where(sea & np.isnan(h), 0.0, h), sea=sea)


def _angles(p: Profiles, eye_z: float) -> FloatArr:
    a = (p.h - eye_z) / p.dist
    return np.where(np.isnan(a), -np.inf, a)


def target_visible(p: Profiles, eye_z: float, target: BoolArr) -> BoolArr:
    """По каждому лучу: видна ли хоть одна точка цели (не заслонена более близкими точками)."""
    a = _angles(p, eye_z)
    prev = np.maximum.accumulate(a, axis=1)
    prev = np.concatenate([np.full((a.shape[0], 1), -np.inf), prev[:, :-1]], axis=1)
    return np.asarray((target & (a >= prev - _EPS)).any(axis=1), dtype=np.bool_)


def horizon_deg(p: Profiles, eye_z: float) -> FloatArr:
    """Угол возвышения горизонта (самого высокого препятствия) по каждому лучу, градусы; пусто → -90."""
    a = _angles(p, eye_z).max(axis=1)
    return np.where(np.isinf(a), -90.0, np.degrees(np.arctan(np.where(np.isinf(a), 0.0, a))))


def landmark_fraction(p: Profiles, eye_z: float, distance: float, top: float, base: float) -> float:
    """Видимая доля ориентира по высоте (от base до top, м над уровнем моря) вдоль одного луча.

    Препятствия ближе чем за 50 м до ориентира не учитываются (это сам ориентир и его подножие).
    """
    mask = p.dist < distance - 50.0
    a = _angles(p, eye_z)[0][mask]
    max_a = float(a.max()) if a.size else -math.inf
    sight_line = eye_z + max_a * distance if math.isfinite(max_a) else -math.inf
    lowest_visible = max(base, sight_line)
    return float(min(1.0, max(0.0, (top - lowest_visible) / (top - base))))
