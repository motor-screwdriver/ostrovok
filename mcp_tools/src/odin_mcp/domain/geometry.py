"""Плоская геометрия в метрах (EPSG:25831): азимуты, секторы, стороны света, площадь."""

import math

SIDES = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")


def bearing_deg(dx: float, dy: float) -> float:
    """Азимут вектора (dx на восток, dy на север): 0 = север, по часовой, [0, 360)."""
    deg = math.degrees(math.atan2(dx, dy)) % 360.0
    return 0.0 if deg >= 360.0 else deg  # -1e-61 % 360 == 360.0 из-за округления


def angle_diff(a: float, b: float) -> float:
    """Наименьшая разность азимутов a - b в диапазоне (-180, 180]."""
    d = (a - b) % 360.0
    return d - 360.0 if d > 180.0 else d


def in_sector(azimuth: float, center: float, half_width: float) -> bool:
    return abs(angle_diff(azimuth, center)) <= half_width + 1e-9


def side_label(azimuth: float) -> str:
    return SIDES[round((azimuth % 360.0) / 45.0) % 8]


def sector_azimuths(center: float, half_width: float, step: float = 1.0) -> list[float]:
    """Азимуты лучей в секторе center ± half_width с шагом step (включая края)."""
    n = round(2 * half_width / step)
    return [(center - half_width + i * step) % 360.0 for i in range(n + 1)]


def arc_azimuths(start: float, end: float, step: float = 1.0) -> list[float]:
    """Азимуты по часовой от start до end включительно (сектор [start, end])."""
    span = (end - start) % 360.0 or 360.0
    n = round(span / step)
    return [(start + i * step) % 360.0 for i in range(n + 1)]


def local_area_km2(ring: list[tuple[float, float]]) -> float:
    """Площадь кольца lon/lat (WGS84) по формуле шнурка в локальной равнопромежуточной проекции.

    # ponytail: погрешность < 0.1% на масштабе города; для регионов > 100 км — PostGIS ST_Area(geography).
    """
    if len(ring) < 3:
        return 0.0
    lat0 = math.radians(sum(p[1] for p in ring) / len(ring))
    k = 111_320.0
    pts = [(lon * k * math.cos(lat0), lat * k) for lon, lat in ring]
    s = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1], strict=True))
    return abs(s) / 2.0 / 1e6


def cell_center(lat: float, lon: float, step: float) -> tuple[float, float]:
    """Центр ячейки сетки step° (WGS84), в которую попадает точка: area-запросы 200 отелей → десяток ячеек."""
    return (
        round((math.floor(lat / step) + 0.5) * step, 4),
        round((math.floor(lon / step) + 0.5) * step, 4),
    )
