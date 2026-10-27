"""Шаблоны просьбы на ресепшен: сторона света, пожелания, этаж — на английском, испанском и русском."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Wish:
    code: str
    title: str
    kind: str  # sea | sunset | sunrise | quiet | sagrada | montjuic | tibidabo | landmark
    name: str | None  # имя ориентира для kind=landmark
    from_floor: int | None


SIDES = {
    "N": ("north", "norte", "север"), "NE": ("north-east", "noreste", "северо-восток"),
    "E": ("east", "este", "восток"), "SE": ("south-east", "sureste", "юго-восток"),
    "S": ("south", "sur", "юг"), "SW": ("south-west", "suroeste", "юго-запад"),
    "W": ("west", "oeste", "запад"), "NW": ("north-west", "noroeste", "северо-запад"),
}  # fmt: skip
WISHES = {
    "sea": ("with a sea view", "con vistas al mar", "с видом на море"),
    "sunset": ("where we can watch the sunset", "desde la que se vea la puesta de sol", "с видом на закат"),
    "sunrise": ("with the sunrise over the sea", "con el amanecer sobre el mar", "с видом на рассвет над морем"),
    "quiet": ("on the quiet side of the building", "en el lado tranquilo del edificio", "на тихой стороне здания"),
    "sagrada": ("with a view of the Sagrada Família", "con vistas a la Sagrada Família", "с видом на Саграду Фамилию"),
    "montjuic": ("with a view of Montjuïc", "con vistas a Montjuïc", "с видом на Монжуик"),
    "tibidabo": ("with a view of Tibidabo", "con vistas al Tibidabo", "с видом на Тибидабо"),
}
LANGS = ("en", "es", "ru")


def _ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _wish(w: Wish, i: int) -> str:
    if w.kind == "landmark":
        return (f"with a view of {w.name}", f"con vistas a {w.name}", f"с видом на {w.name}")[i]
    return WISHES[w.kind][i]


def _clauses(side: str, wishes: tuple[Wish, ...], floor: int, i: int) -> list[str]:
    facing = ("facing {}", "orientada al {}", "окнами на {}")[i].format(SIDES[side][i]) if side in SIDES else None
    parts = [facing] if facing else []
    parts += list(dict.fromkeys(_wish(w, i) for w in wishes))
    if floor > 0:
        parts.append((f"on the {_ordinal(floor)} floor or higher", f"en la planta {floor} o superior",
                      f"не ниже {floor}-го этажа")[i])  # fmt: skip
    return parts


def texts(side: str, wishes: tuple[Wish, ...], floor: int) -> dict[str, str]:
    frames = (
        "Hello! Could we please have a room {}? Thank you!",
        "¡Hola! ¿Podrían darnos una habitación {}? ¡Muchas gracias!",
        "Здравствуйте! Можно, пожалуйста, номер {}? Спасибо!",
    )
    return {lang: frames[i].format(", ".join(_clauses(side, wishes, floor, i))) for i, lang in enumerate(LANGS)}
