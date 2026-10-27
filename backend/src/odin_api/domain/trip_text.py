"""Даты поездки из текста запроса: «в августе», «летом» → ближайший такой месяц или сезон целиком.

Работает, только когда даты не переданы явно: явные date_from/date_to всегда главнее.
"""

import calendar
import re
from datetime import date

from odin_api.domain.qu_rest import only_filler
from odin_api.domain.trip import Trip

_MONTHS = (
    (r"январ\w*", 1), (r"феврал\w*", 2), (r"март\w*", 3), (r"апрел\w*", 4), (r"ма[йяе]", 5), (r"июн\w*", 6),
    (r"июл\w*", 7), (r"август\w*", 8), (r"сентябр\w*", 9), (r"октябр\w*", 10), (r"ноябр\w*", 11), (r"декабр\w*", 12),
    (r"january", 1), (r"february", 2), (r"march", 3), (r"april", 4), (r"may", 5), (r"june", 6), (r"july", 7),
    (r"august", 8), (r"september", 9), (r"october", 10), (r"november", 11), (r"december", 12),
)  # fmt: skip
_SEASONS = {
    "зимой": (12, 2), "весной": (3, 5), "летом": (6, 8), "осенью": (9, 11),
    "winter": (12, 2), "spring": (3, 5), "summer": (6, 8), "autumn": (9, 11),
}  # fmt: skip
_ANY = "(" + "|".join(p for p, _ in _MONTHS) + ")"
_MONTH = re.compile(r"(?<!\w)" + _ANY + r"(?!\w)", re.I)
_WITH_PREP = re.compile(r"(?<!\w)(?:в|во|на|с|до|по|in|for)\s+" + _ANY + r"(?!\w)", re.I)
_SEASON = re.compile(r"(?<!\w)(" + "|".join(_SEASONS) + r")(?!\w)", re.I)


def _month_of(word: str) -> int:
    return next(m for p, m in _MONTHS if re.fullmatch(p, word, re.I))


def _span(text: str) -> tuple[int, int] | None:
    """Первый и последний названный месяц («в июле или августе» → 7–8), иначе сезон.

    Месяц считается, только если хоть один назван с предлогом: «мая» в «1 мая» без «в» — не поездка."""
    if _WITH_PREP.search(text):
        months = [_month_of(w) for w in _MONTH.findall(text)]
        return months[0], months[-1]
    season = _SEASON.search(text)
    return _SEASONS[season.group(1).lower()] if season else None


_TRIP_WORDS = re.compile(r"(?<!\w)(?:(?:в|во|на|с|до|по|или|и|in|or|and)\s+)?" + _ANY + r"(?!\w)", re.I)
_TRIP_VERBS = re.compile(r"(?<!\w)(?:поездк\w*|поед\w*|едем|приед\w*|отпуск\w*|trip)(?!\w)", re.I)  # «поездка в апреле»
_LEFT_ALONE = frozenset({"in", "the", "a", "an", "of", "on", "and", "or", "и", "или", "а", "в", "на"})


def without_trip_words(unmapped: list[str]) -> list[str]:
    """«в декабре», «летом» в нераспознанном — это даты поездки, а не признак: убираем, пустое выбрасываем.

    Иначе объяснение пишет «Пока не проверено: в декабре», а каталог получает заявку на признак «в декабре».
    Голый месяц тоже вырезаем («august low» после «for august»): предлог съели стоп-слова, а датам поездки
    месяц уже принадлежит. Но не трогаем «улица 1 мая» — с цифрой месяц часть названия, а не даты."""
    out = []
    for phrase in unmapped:
        bare_ok = _WITH_PREP.search(phrase) or not re.search(r"\d", phrase)
        rest = _TRIP_WORDS.sub(" ", phrase) if bare_ok else phrase
        rest = " ".join(_TRIP_VERBS.sub(" ", _SEASON.sub(" ", rest)).split()).strip(" ,.;")
        rest = re.sub(r"(?:^(?:и|или|а)\s+|\s+(?:и|или|а)$)", "", rest, flags=re.I).strip(" ,.;")
        if (
            re.search(r"\w{3,}", rest) and not set(rest.lower().split()) <= _LEFT_ALONE and not only_filler(rest)
        ):  # «trip in the summer»
            out.append(rest)
    return out


def trip_in_text(text: str, today: date) -> Trip | None:
    span = _span(text)
    if span is None:
        return None
    first, last = span
    start = date(today.year if first >= today.month else today.year + 1, first, 1)
    end_year = start.year + (1 if last < first else 0)
    return Trip(start, date(end_year, last, calendar.monthrange(end_year, last)[1]))
