"""Поиск отеля по названию в свободном тексте: все значимые слова запроса входят в имя отеля.

«Catalonia Park Güell» и «W Barcelona» — обычные запросы по названию, а не заявки на новый
признак. Название — не признак каталога, поэтому живёт отдельно от QU-правил.
"""

from odin_api.domain.qu_text import normalize, tokenize

FILLER = frozenset(["hotel", "hostal", "отель", "гостиница", "hostel", "hoteles", "the", "a"])


def _tokens(text: str) -> list[str]:
    return [t.text for t in tokenize(normalize(text)) if t.kind in ("word", "num")]


def name_hits(query: str, names: list[tuple[str, str]]) -> list[str]:
    """id отелей, чьё имя содержит все значимые слова запроса; пусто — запрос не про название.

    «Barcelona» не считается опорой: без него запрос «W Barcelona» всё равно находит W,
    а одно слово «отель» никого не находит. Порядок стабильный — как в базе."""
    words = [t for t in _tokens(query) if t not in FILLER]
    support = [t for t in words if t not in ("barcelona", "барселона")]
    if not support:
        return []
    out = []
    for hotel_id, name in names:
        have = set(_tokens(name))
        if all(t in have for t in words):
            out.append(hotel_id)
    return out


def explained(unmapped: list[str], matched: str) -> list[str]:
    """Убирает из unmapped фрагмент, объяснённый названием отеля."""
    return [u for u in unmapped if u != matched]
