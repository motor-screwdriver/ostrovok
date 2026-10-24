"""Фасады здания по контуру: внешняя нормаль рёбер, азимут, группировка в 8 сторон света.

Координаты — метрическая проекция (EPSG:25831): x на восток, y на север. Азимут: 0 = север, по часовой.
"""

import math
from dataclasses import dataclass

Point = tuple[float, float]
SIDES = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
SIDE_LABELS_RU = {
    "N": "северный фасад",
    "NE": "северо-восточный фасад",
    "E": "восточный фасад",
    "SE": "юго-восточный фасад",
    "S": "южный фасад",
    "SW": "юго-западный фасад",
    "W": "западный фасад",
    "NW": "северо-западный фасад",
}


@dataclass(frozen=True)
class Edge:
    start: Point
    end: Point
    azimuth_deg: float  # азимут внешней нормали
    length: float


@dataclass(frozen=True)
class FacadeSide:
    side: str
    azimuth_deg: float  # средний (взвешенный по длине) азимут нормалей стороны
    anchor: Point  # середина самого длинного ребра, отодвинутая наружу
    length_m: float
    edges: int


def signed_area(ring: list[Point]) -> float:
    """> 0 — обход против часовой (CCW), < 0 — по часовой (CW)."""
    pts = _open(ring)
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True)) / 2


def normal_azimuth(dx: float, dy: float, ccw: bool) -> float:
    """Азимут внешней нормали ребра с направлением (dx, dy). У CCW-контура внутренность слева."""
    nx, ny = (dy, -dx) if ccw else (-dy, dx)
    return math.degrees(math.atan2(nx, ny)) % 360


def side_of(azimuth_deg: float) -> str:
    return SIDES[round((azimuth_deg % 360) / 45) % 8]


def outer_edges(ring: list[Point], min_len: float = 4.0) -> list[Edge]:
    pts = _open(ring)
    if len(pts) < 3:
        return []
    area = signed_area(pts)
    if area == 0:
        return []
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1], strict=True):
        length = math.dist(a, b)
        if length >= min_len:
            out.append(Edge(a, b, normal_azimuth(b[0] - a[0], b[1] - a[1], area > 0), length))
    return out


def facade_sides(ring: list[Point], min_len: float = 4.0, offset_m: float = 1.0) -> list[FacadeSide]:
    """Стороны здания в порядке N..NW; пустой список для вырожденного контура."""
    groups: dict[str, list[Edge]] = {}
    for edge in outer_edges(ring, min_len):
        groups.setdefault(side_of(edge.azimuth_deg), []).append(edge)
    return [_side(side, groups[side], offset_m) for side in SIDES if side in groups]


def circular_mean(azimuths: list[float], weights: list[float]) -> float:
    s = sum(w * math.sin(math.radians(a)) for a, w in zip(azimuths, weights, strict=True))
    c = sum(w * math.cos(math.radians(a)) for a, w in zip(azimuths, weights, strict=True))
    return math.degrees(math.atan2(s, c)) % 360


def _side(side: str, edges: list[Edge], offset_m: float) -> FacadeSide:
    longest = max(edges, key=lambda e: e.length)
    rad = math.radians(longest.azimuth_deg)
    mx, my = (longest.start[0] + longest.end[0]) / 2, (longest.start[1] + longest.end[1]) / 2
    anchor = (mx + offset_m * math.sin(rad), my + offset_m * math.cos(rad))
    azimuth = circular_mean([e.azimuth_deg for e in edges], [e.length for e in edges])
    return FacadeSide(side, round(azimuth, 2), anchor, round(sum(e.length for e in edges), 2), len(edges))


def _open(ring: list[Point]) -> list[Point]:
    pts = list(ring)
    return pts[:-1] if len(pts) > 1 and pts[0] == pts[-1] else pts
