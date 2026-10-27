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


def _dp(pts: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    """Дуглас–Пекер для открытой ломаной (рекурсия по самой далёкой точке)."""
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    norm = math.hypot(x2 - x1, y2 - y1)
    dists = [
        abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / norm if norm else math.hypot(x - x1, y - y1)
        for x, y in pts[1:-1]
    ]
    if not dists or max(dists) <= tol:
        return [pts[0], pts[-1]]
    i = dists.index(max(dists)) + 1
    return _dp(pts[: i + 1], tol)[:-1] + _dp(pts[i:], tol)


def simplify_ring(ring: list[tuple[float, float]], max_pts: int) -> list[tuple[float, float]]:
    """Замкнутое кольцо lon/lat → не больше max_pts вершин (с замыкающей), координаты до 5 знаков (~1 м)."""
    open_ring = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else list(ring)
    tol = 1e-5
    out = open_ring
    while len(out) + 1 > max_pts and len(out) > 3:
        out = _dp([*open_ring, open_ring[0]], tol)[:-1]
        tol *= 1.6
    out = [(round(x, 5), round(y, 5)) for x, y in out]
    return [*out, out[0]] if out else []


def simplify_polygon(geometry: dict[str, object], max_pts: int = 150) -> dict[str, object] | None:
    """GeoJSON Polygon/MultiPolygon → то же, упрощённое до ≤ max_pts вершин суммарно. Иной тип/пусто → None.

    # ponytail: бюджет делится поровну между кольцами, дыры не отбрасываются; апгрейд — ST_SimplifyPreserveTopology.
    """
    kind, coords = geometry.get("type"), geometry.get("coordinates")
    if kind == "Polygon" and isinstance(coords, list):
        polys = [coords]
    elif kind == "MultiPolygon" and isinstance(coords, list):
        polys = list(coords)
    else:
        return None
    n_rings = sum(len(p) for p in polys)
    if not n_rings:
        return None
    budget = max(4, max_pts // n_rings)
    rings = [
        [[[x, y] for x, y in simplify_ring([(c[0], c[1]) for c in r], budget)] for r in p if len(r) >= 4] for p in polys
    ]
    if kind == "Polygon":
        return {"type": "Polygon", "coordinates": rings[0]}
    return {"type": "MultiPolygon", "coordinates": rings}
