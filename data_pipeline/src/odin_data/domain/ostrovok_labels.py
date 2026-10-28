"""Независимые метки из карточки отеля на Островке: система эти данные для признаков не использует.

Только то, что карточка утверждает явно: удобство в списке → true. Отсутствие удобства не значит «нет» —
карточки неполные, поэтому false ставим лишь по явному отрицанию («парковка отсутствует», «… не допускается»).
Подстрок мало: «Полотенца для пляжа/бассейна» — не бассейн, «Парковка рядом с отелем» — не парковка отеля
(catalog/features/parking.yaml), поэтому у правила есть исключения.
Вид на море — по названиям и кодам удобств категорий номеров («с видом на море», sea-view): метка уровня отеля
«есть номера с видом на море» сверяется с «хотя бы один фасад видит море» (unit = any).
"""

from typing import Any

# признак -> (подстроки «да», подстроки-исключения, подстроки явного «нет»)
HOTEL_RULES: dict[str, tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]] = {
    "breakfast": (("завтрак",), (), ()),
    "pool": (("бассейн",), ("полотенц", "удобства для бассейна"), ()),
    "parking": (("парковка",), ("рядом", "поблизости", "отсутствует"), ("парковка отсутствует",)),
    "accessible_rooms": (("ограниченными физическими возможностями", "безбарьерный доступ"), (), ()),
    "late_checkin": (("круглосуточная стойка регистрации",), (), ()),
    "crib_available": (("детская кроватка", "детские кроватки"), (), ()),
    "rooftop": (("терраса на крыше", "бассейн на крыше"), (), ()),
    "pets_allowed": (("размещение с домашними животными",), ("не допускается",), ("животными не допускается",)),
}
ROOM_RULES = {  # признак -> подстроки названий/кодов категорий номеров
    "soundproofing": ("soundproofing", "звукоизол"),
    "blackout_curtains": ("blackout",),
}
SEA_VIEW = ("вид на море", "видом на море", "sea-view", "sea view")
SOURCE = "ostrovok_card"


def _says(amenities: frozenset[str], yes: tuple[str, ...], but_not: tuple[str, ...]) -> bool:
    return any(y in a and not any(n in a for n in but_not) for a in amenities for y in yes)


def labels(stars: float | None, amenities: frozenset[str], rooms: tuple[str, ...]) -> list[tuple[str, str, Any]]:
    """(unit, feature_code, true_value) по карточке отеля."""
    out: list[tuple[str, str, Any]] = []
    if stars:
        out.append(("hotel", "stars_official", int(stars)))
    for code, (yes, but_not, no) in HOTEL_RULES.items():
        if _says(amenities, yes, but_not):
            out.append(("hotel", code, True))
        elif _says(amenities, no, ()):
            out.append(("hotel", code, False))
    for code, needles in ROOM_RULES.items():
        if any(n in r for r in rooms for n in needles):
            out.append(("hotel", code, True))
    if any(n in r for r in rooms for n in SEA_VIEW):
        out.append(("any", "sea_view", True))
    return out
