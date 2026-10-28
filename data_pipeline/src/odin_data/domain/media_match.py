"""Выбор фото отеля из кандидатов Commons: имя отеля в названии/категориях/описании + близость геометки.

Фото рядом без названия отеля (флаги Mapfre у Sofitel, солнечные часы у SB Icària) в pick() не годятся; для отелей
без единого фото nearest() даёт вид улицы рядом — отдельный источник wikimedia_nearby, в выдаче последним.
"""

import math
import re
from dataclasses import dataclass, field

from odin_data.domain.matching import normalize_name

NEAR_M = 80.0  # «снято у входа»
FAR_M = 150.0
HOTEL_RE = re.compile(r"\bhotel(?:es|s)?\b|\bhostal\b", re.IGNORECASE)
MIN_RATIO = 0.67
VIDEO = (".webm", ".ogv")
#: Не вид улицы: люди, транспорт, еда, растения, знаки, искусство — для запасного фото nearest() не годятся.
NOT_SCENE = re.compile(
    r"people|portrait|women|\bmen\b|person|vehicle|\bbus(es)?\b|\bcars?\b|automobile|food|cuisine|flag|estelada"
    r"|\bsigns?\b|marking|arrow|traffic|plant|flower|\btrees?\b|sculpture|statue|\bbust\b|mural|graffiti"
    r"|demonstration|protest|manifestaci|almanac",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Photo:
    url: str
    thumb_url: str | None
    title: str
    license: str | None
    author: str | None
    lat: float | None = None
    lon: float | None = None
    categories: tuple[str, ...] = ()
    description: str = ""
    via: str = "geo"  # geo | search | category | wikidata | website | ostrovok | openverse | flickr
    extra: dict[str, str] = field(default_factory=dict, compare=False)


def tokens(text: str) -> set[str]:
    return set(normalize_name(text).split())


def name_tokens(hotel_name: str) -> set[str]:
    return tokens(hotel_name)


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(a))


def distance_m(photo: Photo, lat: float, lon: float) -> float | None:
    return None if photo.lat is None or photo.lon is None else haversine_m(lat, lon, photo.lat, photo.lon)


def _ratio(need: set[str], text: str) -> float:
    return len(need & tokens(text)) / len(need) if need else 0.0


def _named_category(need: set[str], categories: tuple[str, ...]) -> bool:
    """Категория Commons названа по отелю: все слова имени есть в одной категории (для 1 слова — вместе с «hotel»)."""
    return any(_ratio(need, c) >= 1 and (len(need) >= 2 or bool(HOTEL_RE.search(c))) for c in categories)


def _local(photo: Photo, lat: float, lon: float) -> bool:
    """Фото не из другого города: геометка ≤ 400 м, а без геометки — в названии/категориях есть Barcelona."""
    d = distance_m(photo, lat, lon)
    if d is not None:
        return d <= 400
    return "barcelona" in f"{photo.title} {' '.join(photo.categories)}".lower()


def _text_only(photo: Photo, hotel: str) -> float:
    """Без геометки (Openverse): все слова имени, «hotel» и Barcelona в заголовке или тегах."""
    text = f"{photo.title} {' '.join(photo.categories)}"
    need = name_tokens(hotel)
    # Артикль — часть имени: La Pau не совпадает с улицей Pau Claris или Sant Pau.
    names = re.findall(r"\b(?:la|el|los|les)\s+\w+", hotel.lower())
    if any(re.search(r"\b" + re.escape(name) + r"\b", text, re.IGNORECASE) is None for name in names):
        return 0.0
    if not need or _ratio(need, text) < 1 or "barcelona" not in text.lower():
        return 0.0
    return 1.5 if HOTEL_RE.search(text) else 0.0


def score(photo: Photo, hotel: str, lat: float, lon: float) -> float:
    """0 — не подходит. Чем больше, тем увереннее, что на фото именно этот отель."""
    if photo.via in {"website", "ostrovok"}:  # сайт этого отеля (не сети) или его галерея на Островке
        return 3.0
    if photo.via == "openverse":
        return _text_only(photo, hotel)
    return _commons_score(photo, hotel, lat, lon)


def _commons_score(photo: Photo, hotel: str, lat: float, lon: float) -> float:
    need = name_tokens(hotel)
    named = _named_category(need, photo.categories)
    if (
        photo.via == "wikidata"
    ):  # P18 бывает от другого объекта (Moxy -> Expo Hotel): нужна локальность и имя или геометка
        d = distance_m(photo, lat, lon)
        near = d is not None and d <= 400
        return 3.0 if named or near or _ratio(need, photo.title) >= MIN_RATIO else 0.0
    if named:
        return 3.0 if _local(photo, lat, lon) else 0.0
    text = f"{photo.title} {' '.join(photo.categories)}"  # описание только для слова hotel: в нём бывают чужие адреса
    ratio, d = _ratio(need, text), distance_m(photo, lat, lon)
    has_hotel = bool(HOTEL_RE.search(f"{text} {photo.description}"))
    if ratio < MIN_RATIO or (d is not None and d > 400) or (len(need) == 1 and not has_hotel):
        return 0.0
    if d is not None and d <= FAR_M:
        return 2.0 if ratio >= 1 or has_hotel else 1.0
    if d is None:  # без геометки доверяем только названию файла: имя целиком (2+ слов), «hotel» и Barcelona
        in_title = _ratio(need, photo.title) >= 1 and len(need) >= 2 and "barcelona" in photo.title.lower()
        return 1.5 if in_title and HOTEL_RE.search(photo.title) else 0.0
    return 1.5 if has_hotel and ratio >= 1 else 0.0


def pick(photos: list[Photo], hotel: str, lat: float, lon: float, limit: int = 3) -> list[Photo]:
    def rank(item: tuple[float, Photo]) -> tuple[float, float, str]:
        d = distance_m(item[1], lat, lon)
        return -item[0], 9e9 if d is None else d, item[1].title

    good = sorted(((score(p, hotel, lat, lon), p) for p in photos), key=rank)
    out: list[Photo] = []
    for sc, p in good:
        if sc >= 1.0 and all(p.url != q.url for q in out):
            out.append(p)
    return out[:limit]


def nearest(photos: list[Photo], lat: float, lon: float, limit: int = 3) -> list[Photo]:
    """Запасной вид: ближайшие геофото улицы (не обязательно сам отель) — для отелей, где pick() ничего не нашёл."""

    def street_view(p: Photo) -> bool:
        about = f"{p.title} {' '.join(p.categories)}"
        return bool(p.thumb_url) and not p.url.endswith(VIDEO) and not NOT_SCENE.search(about)

    still = [p for p in photos if street_view(p) and distance_m(p, lat, lon) is not None]
    out = sorted({p.url: p for p in still}.values(), key=lambda p: distance_m(p, lat, lon) or 0.0)
    return out[:limit]
