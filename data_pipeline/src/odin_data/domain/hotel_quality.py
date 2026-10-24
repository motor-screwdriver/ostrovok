"""Качество списка отелей: дубликаты (имя + расстояние + адрес) и не-отели (хостелы, квартиры, резиденции).

Чистая логика над Entry — одна и для сведения при загрузке (hotels), и для разметки уже загруженной БД (flags).
Отели с собственным кодом реестра туризма никогда не считаются дубликатами друг друга (Derby и Gran Derby — разные).
"""

import math
import re
import unicodedata
from dataclasses import dataclass

from odin_data.domain.matching import name_similarity

DUP_MAX_M = 150.0
DUP_NEAR_M = 60.0  # рядом хватает слабого сходства имён (ребрендинг: «Occidental Atenea» -> «Barceló Antenea»)
DUP_NEAR_SIM = 0.5  # «Suites Center» рядом с «Casa Fuster» (0.47) — разные отели
TINY_PLACES = 10  # запись реестра без категории и с таким числом мест — не отель
LODGING = re.compile(r"hotel|hostal|aparthotel|apartament|suites?\b|resort|pensi|inn\b", re.IGNORECASE)
NOT_HOTEL = re.compile(r"residenc|hostel|guest ?house|albergue|bed and|bed &|casa de |apartments?\b", re.IGNORECASE)


@dataclass(frozen=True)
class Entry:
    key: str
    name: str
    x: float | None
    y: float | None
    address_key: str | None = None
    registry_code: str | None = None
    registry_places: int | None = None
    registry_modality: str | None = None
    has_bcn: bool = False
    n_sources: int = 1
    has_website: bool = False
    has_stars_tag: bool = False


@dataclass(frozen=True)
class Flag:
    reason: str  # duplicate | not_hotel
    detail: str
    of: str | None = None  # key записи-победителя для duplicate


def evidence(e: Entry) -> tuple[int, int, int, int]:
    """Чем больше, тем надёжнее запись: реестр > Open Data BCN > число источников > сайт/звёзды."""
    return (e.registry_code is not None, e.has_bcn, e.n_sources, e.has_website + e.has_stars_tag)


def _ascii(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()


def not_hotel(e: Entry) -> Flag | None:
    if e.registry_code:  # официальная запись: смотрим только на пустую «категорию» у микро-объектов
        tiny = e.registry_modality == "No aplica" and (e.registry_places or 0) <= TINY_PLACES
        return Flag("not_hotel", f"реестр: без категории, {e.registry_places} мест") if tiny else None
    if e.has_bcn:
        return None
    name = _ascii(e.name)
    if NOT_HOTEL.search(name):
        return Flag("not_hotel", "название: хостел/квартира/резиденция, в реестре и Open Data BCN нет")
    if not LODGING.search(name) and not e.has_website and not e.has_stars_tag:
        return Flag("not_hotel", "нет в реестре и Open Data BCN, ни сайта, ни звёзд, в названии нет «hotel»")
    return None


def _dist(a: Entry, b: Entry) -> float | None:
    if None in (a.x, a.y, b.x, b.y):
        return None
    return math.hypot(a.x - b.x, a.y - b.y)  # type: ignore[operator]


def is_duplicate(a: Entry, b: Entry) -> bool:
    d = _dist(a, b)
    if d is None or d > DUP_MAX_M:
        return False
    if a.address_key and a.address_key == b.address_key:
        return True
    sim = name_similarity(a.name, b.name)
    return sim >= 0.6 or (d <= DUP_NEAR_M and sim >= DUP_NEAR_SIM)


def find_flags(entries: list[Entry]) -> dict[str, Flag]:
    """{key: Flag} записей, которые надо скрыть. Дубликат важнее «не-отеля»; победитель — запись с большим evidence."""
    flags: dict[str, Flag] = {}
    ranked = sorted(entries, key=evidence, reverse=True)
    for i, loser in enumerate(ranked):
        if loser.registry_code:
            continue
        for winner in ranked[:i]:
            if winner.key not in flags and is_duplicate(winner, loser):
                flags[loser.key] = Flag("duplicate", f"дубликат «{winner.name}»", winner.key)
                break
    for e in entries:
        if e.key not in flags and (f := not_hotel(e)) is not None:
            flags[e.key] = f
    return flags
