"""Сведение отелей из нескольких источников по нормализованному имени, расстоянию и адресу."""

import math
import re
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from typing import Any

STOPWORDS = frozenset(
    [
        "hotel",
        "hotels",
        "hostal",
        "hostel",
        "hotel-apartament",
        "aparthotel",
        "apartaments",
        "apartments",
        "apartamentos",
        "h",
        "the",
        "el",
        "la",
        "les",
        "los",
        "l",
        "de",
        "del",
        "d",
        "by",
        "bcn",
        "barcelona",
        "boutique",
        "and",
        "i",
        "y",
        "&",
        "spa",
        "suites",
        "suite",
    ]
)
_NON_WORD = re.compile(r"[^a-z0-9]+")


@dataclass
class Candidate:
    source: str  # osm | overture | bcn_hotels | tourism_registry
    source_id: str
    name: str
    x: float | None = None  # EPSG:25831, None если у источника нет координат (реестр)
    y: float | None = None
    address_key: str | None = None  # нормализованные «улица номер»
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Match:
    candidate: Candidate
    distance_m: float | None
    score: float


def normalize_name(name: str) -> str:
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    tokens = [t for t in _NON_WORD.split(text) if t and t not in STOPWORDS]
    return " ".join(tokens)


def name_similarity(a: str, b: str) -> float:
    na, nb = normalize_name(a), normalize_name(b)
    if not na or not nb:
        return 0.0
    ta, tb = set(na.split()), set(nb.split())
    jaccard = len(ta & tb) / len(ta | tb)
    containment = len(ta & tb) / min(len(ta), len(tb))
    return max(SequenceMatcher(None, na, nb).ratio(), jaccard, 0.9 * containment)


def address_key(street: str | None, number: str | None) -> str | None:
    if not street or not number:
        return None
    num = re.match(r"\d+", number.strip())
    if not num:
        return None
    street_norm = " ".join(t for t in normalize_name(street).split() if t not in {"carrer", "c", "calle", "placa"})
    return f"{street_norm} {int(num.group())}" if street_norm else None


def point_score(similarity: float, distance_m: float, max_distance_m: float = 150.0) -> float | None:
    """Совпадение двух точечных записей: близко и похоже по имени. None — не та же сущность."""
    if distance_m > max_distance_m:
        return None
    if similarity >= 0.6 or (distance_m <= 25 and similarity >= 0.4):
        return round(similarity * (1 - 0.5 * distance_m / max_distance_m), 4)
    return None


def match_points(masters: list[Candidate], others: list[Candidate], max_distance_m: float = 150.0) -> dict[int, Match]:
    """Каждой записи из others — не более одного мастера и наоборот (жадно по убыванию score).

    Возвращает {индекс мастера: Match}."""
    pairs: list[tuple[float, int, int, float]] = []
    for oi, other in enumerate(others):
        if other.x is None or other.y is None:
            continue
        for mi, master in enumerate(masters):
            if master.x is None or master.y is None:
                continue
            dist = math.hypot(master.x - other.x, master.y - other.y)
            score = point_score(name_similarity(master.name, other.name), dist, max_distance_m)
            if score is not None:
                pairs.append((score, mi, oi, dist))
    return _greedy(pairs, others)


def match_by_address(masters: list[Candidate], others: list[Candidate]) -> dict[int, Match]:
    """Для источников без координат: адрес совпал и имя похоже, либо имя почти идентично."""
    pairs: list[tuple[float, int, int, float]] = []
    for oi, other in enumerate(others):
        for mi, master in enumerate(masters):
            sim = name_similarity(master.name, other.name)
            same_addr = bool(other.address_key) and other.address_key == master.address_key
            if (same_addr and sim >= 0.4) or sim >= 0.95:
                pairs.append((round(sim + (0.5 if same_addr else 0.0), 4), mi, oi, -1.0))
    return _greedy(pairs, others)


def _greedy(pairs: list[tuple[float, int, int, float]], others: list[Candidate]) -> dict[int, Match]:
    used_m: dict[int, Match] = {}
    used_o: set[int] = set()
    for score, mi, oi, dist in sorted(pairs, key=lambda p: (-p[0], p[1], p[2])):
        if mi in used_m or oi in used_o:
            continue
        used_m[mi] = Match(others[oi], None if dist < 0 else round(dist, 1), score)
        used_o.add(oi)
    return used_m
