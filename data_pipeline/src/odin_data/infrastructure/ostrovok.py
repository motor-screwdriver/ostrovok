"""Фото отеля с Островка: подсказка поиска (multicomplete) находит отель по имени в Барселоне, страница отеля
отдаёт галерею (шаблоны cdn.ostrovok.ru/t/{size}/content/...). Порядок — как в галерее: первое фото главное.

Островок и так показывает эти фото, мы их не перевыкладываем: ссылки на CDN Островка (CORS *, кэш навсегда).
Соответствие: все значимые слова нашего названия есть в названии на Островке (опечатки «Brummel/Brummell» прощаются),
а однословное или частичное совпадение имени подтверждается адресом — номер дома и слово улицы.
"""

import json
import re
import time
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import httpx

from odin_data.domain.media_match import Photo, name_tokens, tokens
from odin_data.infrastructure.http import SourceUnavailable

SITE = "https://ostrovok.ru"
REGION = "Barcelona"
BROWSER = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36"}
IMAGE = re.compile(r'"category":"([^"]*)","categoryEnum":\d+,"tmpl":"(https://cdn\.ostrovok\.ru/t/\{size\}/[^"]+)"')
THUMB, FULL = "640x400", "1024x768"
LOOKALIKE = str.maketrans("АВСЕНКМОРТХаеорсух", "ABCEHKMOPTXaeopcyx")  # «Сatalonia» с кириллической С
NUMBER = re.compile(r"\d+")
STREET_WORDS = {"carrer", "calle", "avinguda", "avenida", "passeig", "paseo", "passatge", "placa", "plaza",
                "del", "dels", "les", "los"}  # fmt: skip
INNER_DOT = re.compile(r"(?<=\w)[.·](?=\w)")  # «Paral.lel», «Paral·lel» → parallel


def _get(url: str, **params: Any) -> httpx.Response:
    for attempt in range(3):
        try:
            resp = httpx.get(url, params=params, headers=BROWSER, follow_redirects=True, timeout=30)
            resp.raise_for_status()
            return resp
        except httpx.HTTPError as exc:
            error = exc
            time.sleep(2 * (attempt + 1))  # лимит запросов Островка: ждём и повторяем
    raise SourceUnavailable(f"ostrovok: {error}")


def _words(text: str) -> set[str]:
    return tokens(INNER_DOT.sub("", text.translate(LOOKALIKE)))


def _close(word: str, words: set[str]) -> bool:
    return any(SequenceMatcher(None, word, x).ratio() >= 0.85 for x in words)


def name_share(ours: str, theirs: str) -> float:
    """Доля слов нашего названия, у которых в их названии есть слово-близнец (опечатка/транслит допустимы)."""
    need, have = name_tokens(ours), _words(theirs)
    return sum(_close(w, have) for w in need) / len(need) if need else 0.0


def same_address(ours: str | None, theirs: str) -> bool:
    if not ours:
        return False
    theirs_words = _words(theirs)
    street = [w for w in _words(ours) if len(w) >= 3 and w not in STREET_WORDS and _close(w, theirs_words)]
    return bool(set(NUMBER.findall(ours)) & set(NUMBER.findall(theirs))) and bool(street)


def matches(name: str, address: str | None, hit: dict[str, Any]) -> bool:
    if hit.get("region_name_en") != REGION:
        return False
    share, at = name_share(name, hit["hotel_name"]), same_address(address, hit.get("hotel_address") or "")
    # тот же дом (улица и номер) — тот же отель, даже переименованный: NH Barcelona del Mar → Catalonia Barcelona Beach
    # ponytail: два отеля в одном доме спутаются; понадобится — сверять ещё и координаты из карточки
    return (share == 1 and len(name_tokens(name)) >= 2) or at


def find(name: str, address: str | None) -> dict[str, Any] | None:
    """Сначала по названию, затем по адресу: «Plaça Glories» у нас и «Pza Glories» на Островке по имени не находятся."""
    queries = [name if "barcelona" in name.lower() else f"{name} Barcelona"]
    if address:
        queries.append(f"{address} Barcelona")
    for query in queries:
        found = _get(f"{SITE}/api/site/multicomplete.json", query=query, locale="ru").json()
        hits: list[dict[str, Any]] = found.get("hotels") or []
        if hit := next((h for h in hits if matches(name, address, h)), None):
            return hit
    return None


def parse_gallery(page: str, hotel: str) -> list[Photo]:
    seen: dict[str, Photo] = {}
    for i, (category, tmpl) in enumerate(IMAGE.findall(page)):
        if tmpl not in seen:
            title = f"Ostrovok {i + 1:02}: {category}"  # номер держит порядок галереи в pick()
            seen[tmpl] = Photo(tmpl.replace("{size}", FULL), tmpl.replace("{size}", THUMB), title, None, hotel,
                               via="ostrovok")  # fmt: skip
    return list(seen.values())


def photos(name: str, address: str | None) -> list[Photo]:
    hotel = find(name, address)
    if not hotel:
        return []
    page = _get(f"{SITE}/hotel/{hotel['slug']}/mid{hotel['master_id']}/{hotel['otahotel_id']}/").text
    return parse_gallery(page, f"Островок: {hotel['hotel_name']}")


@dataclass(frozen=True)
class Facts:
    """Что Островок знает об отеле: звёзды, удобства и названия категорий номеров (с их удобствами)."""

    stars: float | None
    amenities: frozenset[str]  # названия удобств в нижнем регистре: «завтрак», «открытый бассейн», ...
    rooms: tuple[str, ...]  # «номер standard с видом на море» + коды удобств номера («sea-view», «balcony»)
    reviews: tuple[str, ...] = ()  # избранные отзывы гостей: «минусы» + свободный текст (до 20 на отель)


STARS = re.compile(r'"starRating":\s*\{\s*"@type":\s*"Rating",\s*"ratingValue":\s*"([\d.]+)"')
AMENITY = re.compile(r'"amenityId":\d+,"name":"([^"]+)"')
ROOM = re.compile(r'"mainName":"([^"]*)"\},"roomAmenityData":\[([^\]]*)\]')
REVIEWS = '"featuredReviews":'


def _reviews(html: str) -> tuple[str, ...]:
    at = html.find(REVIEWS)
    if at < 0:
        return ()
    items, _ = json.JSONDecoder().raw_decode(html, at + len(REVIEWS))
    return tuple(f"{r.get('reviewMinus') or ''}\n{r.get('text') or ''}" for r in items)


def parse_facts(html: str) -> Facts:
    stars = STARS.search(html)
    groups = html.find('"amenityGroups"')
    amenities = AMENITY.findall(html[groups : html.find("]}]", groups)]) if groups >= 0 else []
    rooms = tuple((name + " " + codes.replace('"', "")).lower() for name, codes in ROOM.findall(html))
    stars_value = float(stars.group(1)) if stars else None
    return Facts(stars_value, frozenset(a.lower() for a in amenities), rooms, _reviews(html))


def page(hotel: dict[str, Any], cache: Path) -> str:
    """HTML карточки; копия в .cache (в репозиторий и дамп не попадает), повторный прогон не ходит в сеть."""
    path = cache / f"{hotel['master_id']}.html"
    if not path.exists():
        url = f"{SITE}/hotel/{hotel['slug']}/mid{hotel['master_id']}/{hotel['otahotel_id']}/"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_get(url).text, encoding="utf-8")
    return path.read_text(encoding="utf-8")


def facts(name: str, address: str | None, cache: Path) -> Facts | None:
    hotel = find(name, address)
    return parse_facts(page(hotel, cache)) if hotel else None
