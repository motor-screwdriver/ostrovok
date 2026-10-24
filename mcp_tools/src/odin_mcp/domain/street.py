"""Проезд к отелю по OSM: на какую улицу выходит вход и можно ли по ней подъехать на машине.

Вход — это не «ближайшая линия» (рядом всегда тротуар-footway), а улица из адреса отеля; адрес не сошёлся с
названиями дорог рядом — берём ближайшую дорожную улицу (без footway/cycleway/steps/path).
"""

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

# highway, по которым ездят машины (service — только проезды; парковочные/дворовые отсекаются ниже)
DRIVABLE = frozenset(
    {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "service"}
    | {"motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"}
)
STREET_CLASSES = DRIVABLE | {"pedestrian"}
SKIP_SERVICE = frozenset({"parking_aisle", "driveway", "drive-through", "emergency_access"})
NO_CARS = frozenset({"no", "private", "delivery", "agricultural", "forestry", "customers"})
# «С» (Carrer), «Pg», «Av» … в адресах реестра — сокращённый тип улицы; артикли и предлоги не несут смысла
_WORDS = (
    "c carrer calle cl pg passeig paseo av avda avinguda avenida rda ronda pl placa plaza pca ptge passatge "
    "travessera tr rbla rambla gv gran via ctra carretera bda baixada cami camino "
    "de del dels la las les los el els l d en"
)
STREET_WORDS = frozenset(_WORDS.split())


NEAREST_MAX_M = 30.0  # адрес не сошёлся: ближайшая улица дальше этого — вход не определён
GROUP_SLACK_M = 25.0


@dataclass(frozen=True)
class Street:
    name: str | None
    highway: str
    distance_m: float
    drivable: bool


def _tokens(text: str) -> frozenset[str]:
    """Значимые слова названия без скобок («… (lateral mar)») и без типа улицы/артиклей."""
    plain = unicodedata.normalize("NFKD", re.sub(r"\(.*?\)", " ", text.lower())).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z]+", plain.replace("'", " "))
    return frozenset(w for w in words if w not in STREET_WORDS)


def address_street(address: str | None) -> frozenset[str]:
    """Значимые слова улицы из адреса: «C Jaume I 11» → {jaume}; числа и тип улицы отброшены."""
    return _tokens(re.split(r"\d", address or "", maxsplit=1)[0])


def _no_cars(tags: dict[str, Any]) -> bool:
    """Самый специфичный из motor_vehicle > vehicle > access решает (access=no + motor_vehicle=destination → можно)."""
    for key in ("motor_vehicle", "vehicle", "access"):
        if key in tags:
            return str(tags[key]) in NO_CARS
    return False


def is_drivable(tags: dict[str, Any]) -> bool:
    """По OSM-тегам: класс допускает машины и нет запрета (motor_vehicle/vehicle/access = no|private|delivery …)."""
    return str(tags.get("highway", "")) in DRIVABLE and not _no_cars(tags)


def to_street(name: str | None, tags: dict[str, Any], distance_m: float) -> Street | None:
    """None — не улица входа: проезд внутри парковки/двора (parking_aisle, driveway)."""
    if str(tags.get("service", "")) in SKIP_SERVICE:
        return None
    return Street(name, str(tags.get("highway", "")), distance_m, is_drivable(tags))


@dataclass(frozen=True)
class Access:
    street: Street
    car_access: bool
    matched_by: str  # address | nearest


def _entrance(streets: list[Street], address: str | None) -> tuple[Street, str] | None:
    want = address_street(address)
    named = [(s, _tokens(s.name)) for s in streets if s.name]
    if want:  # сначала точное совпадение слов, затем вложенное («Sant Antoni» ⊂ «Sant Antoni Maria Claret»)
        rules: tuple[Callable[[frozenset[str]], bool], ...] = (
            lambda t: t == want,
            lambda t: bool(t) and (want <= t or t <= want),
        )
        for ok in rules:
            for s, toks in named:
                if ok(toks):
                    return s, "address"
    if named and named[0][0].distance_m <= NEAREST_MAX_M:  # адрес не сошёлся: только явная ближайшая именованная улица
        return named[0][0], "nearest"
    return None


def decide_access(streets: list[Street], address: str | None) -> Access | None:
    """Улицы отсортированы по расстоянию. None — вход определить нельзя (нет улиц/адрес не сошёлся и ближайшая далеко).

    Вход проезжий, если проезжа его улица или другой сегмент той же улицы (боковые полосы, разделённая проезжая часть)
    не дальше чем на GROUP_SLACK_M за ближайшим.
    """
    found = _entrance(streets, address)
    if found is None:
        return None
    street, how = found
    same = _tokens(street.name or "")
    group = [
        s for s in streets if s.name and _tokens(s.name) == same and s.distance_m <= street.distance_m + GROUP_SLACK_M
    ]
    return Access(street, street.drivable or any(s.drivable for s in group), how)
