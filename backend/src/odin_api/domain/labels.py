"""Человеческие подписи: юнит («западный фасад, с 5-го этажа») и значение признака."""

from typing import Any

from odin_api.domain.models import Scalar


def unit_label(level: str, label: str, details: dict[str, Any]) -> str | None:
    """Подпись юнита для объяснения. Для уровня отеля подпись не нужна."""
    if level == "hotel":
        return None
    if level == "room":  # номер на одном этаже: «с 5-го этажа» фасада к нему не относится
        return label
    floor = details.get("from_floor")
    if isinstance(floor, int) and not isinstance(floor, bool) and floor > 0:
        return f"{label}, с {floor}-го этажа"
    return label


def format_number(x: float) -> str:
    """Десятичная запятая: подписи интерфейса русские («2,5 км», а не «2.5 км»)."""
    return (f"{x:.1f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)).replace(".", ",")


_UNITS_RU = {"min": "мин", "m": "м", "km": "км", "1/km2": "на км²", "km2": "км²", "kg": "кг"}


def format_value(value: Scalar, unit: str | None) -> str:
    if value is None:
        return "нет данных"
    if isinstance(value, bool):
        return "да" if value else "нет"
    if isinstance(value, int | float):
        return f"{format_number(value)} {_UNITS_RU.get(unit, unit)}" if unit else format_number(value)
    return _ENUM_RU.get(value, value)


# значения enum каталога по-русски (качество воды, туристическая нагрузка) — тот же словарь, что во frontend/core/format
_ENUM_RU = {
    "excellent": "отличное", "good": "хорошее", "sufficient": "удовлетворительное", "poor": "плохое",
    "low": "низкая", "medium": "средняя", "high": "высокая", "very_high": "очень высокая",
}  # fmt: skip


_MONTHS_RU = (
    ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"]
)  # fmt: skip


def _month_runs(months: list[int]) -> list[list[int]]:
    """Непрерывные отрезки; декабрь и январь соседние («ноябрь–январь»), если это не весь год."""
    runs: list[list[int]] = []
    for m in months:
        if runs and runs[-1][-1] == m - 1:
            runs[-1].append(m)
        else:
            runs.append([m])
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][-1] == 12:
        runs[0] = [*runs.pop(), *runs[0]]
    return runs


def format_months(raw: Any) -> str | None:
    """[3,4,5] → «март–май»; [3,8,10] → «март, август, октябрь»: разрыв никогда не склеивается в диапазон."""
    if not isinstance(raw, list):
        return None
    months = sorted({m for m in raw if isinstance(m, int) and not isinstance(m, bool) and 1 <= m <= 12})
    if not months:
        return None
    if len(months) == 12:
        return "круглый год"
    parts = []
    for run in _month_runs(months):
        names = [_MONTHS_RU[m - 1] for m in run]
        parts.append(f"{names[0]}–{names[-1]}" if len(run) >= 3 else ", ".join(names))
    return ", ".join(parts)


_MONTHS_IN = [
    "январе", "феврале", "марте", "апреле", "мае", "июне",
    "июле", "августе", "сентябре", "октябре", "ноябре", "декабре",
]  # fmt: skip


def trip_phrase(raw: Any) -> str | None:
    """[7] → «в июле»; [7, 8] → «в июле–августе»; [6, 8] → «в июне, августе»."""
    if not isinstance(raw, list) or not raw:
        return None
    parts = []
    for run in _month_runs(sorted({m for m in raw if isinstance(m, int) and 1 <= m <= 12})):
        names = [_MONTHS_IN[m - 1] for m in run]
        parts.append(f"{names[0]}–{names[-1]}" if len(run) >= 2 else names[0])
    return "в " + ", ".join(parts) if parts else None


def format_beyond(value: Scalar, unit: str | None) -> str:
    """Признак с if_none хранит радиус поиска: «дальше 1,5 км», а не «1500 м»."""
    if unit == "m" and isinstance(value, int | float) and value >= 1000:
        return "дальше " + format_number(round(value / 1000, 1)) + " км"
    return f"дальше {format_value(value, unit)}"


def _season_detail(details: dict[str, Any]) -> str | None:
    phrase, share = trip_phrase(details.get("trip_months")), details.get("season_share")
    if phrase is None:
        return None
    if share == 1:
        return f"{phrase} — в сезон"
    return f"{phrase} — сезон лишь частично" if isinstance(share, float) and share > 0 else phrase


# ponytail: подписи только для известных ключей details; новый ключ просто не попадёт в шаблон.
_DETAIL_FORMATS: dict[str, str] = {
    "db": "ночью {} дБ",
    "distance_m": "{} м",
    "max_weight_kg": "до {} кг",
    "fee_eur_per_night": "{} €/ночь",
    "station": "станция {}",
    "beach": "пляж {}",
    "category": "{}",
}


def format_details(details: dict[str, Any]) -> list[str]:
    out = []
    for key, fmt in _DETAIL_FORMATS.items():
        v = details.get(key)
        if v is None or isinstance(v, bool | dict | list):
            continue
        out.append(fmt.format(format_number(v) if isinstance(v, float) else v))
    if details.get("crosses_major_road") is True:
        out.append("через магистраль")
    text = format_months(details.get("months"))
    if text:
        out.append(f"месяцы {text}" if text != "круглый год" else text)
    season = _season_detail(details)
    if season:
        out.append(season)
    if isinstance(details.get("trip_dates"), str):
        out.append(f"на даты {details['trip_dates']}")
    return out
