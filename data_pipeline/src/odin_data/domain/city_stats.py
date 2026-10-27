"""Сводки городских наборов без ввода-вывода: пляжи по ежедневным сводкам, тарифы уличной парковки, тяжесть ДТП."""

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

SEASON = frozenset({6, 7, 8, 9})  # купальный сезон Барселоны: июнь–сентябрь
WATER_MONTHS = frozenset({7, 8})
FLAGS = {"verda": "green", "groga": "yellow", "vermella": "red"}
# Тип участка BSM → (зона, может ли встать гость). VR — только жители, DUM/BUS — погрузка и автобусы.
STREET_ZONES = {"AZL": ("blue", True), "VM": ("green", True), "VR": ("green_residents", False)}


@dataclass(frozen=True)
class BeachReport:
    beach_id: str
    name: str
    year: int
    month: int
    flag: str | None  # green | yellow | red | None (нет флага в сводке)
    jellyfish: bool
    water_c: float | None
    lat: float
    lon: float


def _pct(part: int, total: int) -> float:
    return round(100 * part / total, 1) if total else 0.0


def beach_summary(reports: Iterable[BeachReport]) -> dict[str, dict[str, Any]]:
    """По пляжу за купальные сезоны: доли сводок с зелёным/жёлтым/красным флагом и с медузами, вода июль–август."""
    by_beach: dict[str, list[BeachReport]] = defaultdict(list)
    for r in reports:
        if r.month in SEASON:
            by_beach[r.beach_id].append(r)
    out: dict[str, dict[str, Any]] = {}
    for bid, rs in sorted(by_beach.items()):
        flags = [r.flag for r in rs if r.flag]
        if not flags:
            continue
        water = [r.water_c for r in rs if r.water_c is not None and r.month in WATER_MONTHS]
        years = sorted({r.year for r in rs})
        out[bid] = {
            "name": rs[0].name, "lat": rs[0].lat, "lon": rs[0].lon, "reports": len(rs),
            **{f"{flag}_pct": _pct(flags.count(flag), len(flags)) for flag in ("green", "yellow", "red")},
            "jellyfish_pct": _pct(sum(r.jellyfish for r in rs), len(rs)),
            "water_c": round(sum(water) / len(water), 1) if water else None, "seasons": f"{years[0]}-{years[-1]}",
            **_beach_months(rs),
        }  # fmt: skip
    return out


def _beach_months(rs: list[BeachReport]) -> dict[str, list[float | None]]:
    """Те же доли по месяцам (12 значений с января, None — сводок за месяц нет): для дат поездки."""
    green: list[float | None] = [None] * 12
    jelly: list[float | None] = [None] * 12
    for m in range(1, 13):
        month = [r for r in rs if r.month == m]
        flags = [r.flag for r in month if r.flag]
        if flags:
            green[m - 1] = _pct(flags.count("green"), len(flags))
            jelly[m - 1] = _pct(sum(r.jellyfish for r in month), len(month))
    return {"green_pct_by_month": green, "jellyfish_pct_by_month": jelly}


def month_means(points: Iterable[tuple[int, int, float]]) -> list[float | None]:
    """(год, месяц, значение за этот месяц года) → среднее по годам для каждого месяца; нет данных — None."""
    by_month: dict[int, list[float]] = defaultdict(list)
    for _, month, value in points:
        by_month[month].append(value)
    return [round(sum(v) / len(v), 1) if (v := by_month.get(m)) else None for m in range(1, 13)]


def daily_pollen_months(times: list[str], series: Mapping[str, list[float | None]]) -> list[float | None]:
    """Почасовая пыльца CAMS по видам → среднее за месяц суммы дневных максимумов видов (зёрен/м³)."""
    daily: dict[str, dict[str, float]] = defaultdict(dict)
    for i, t in enumerate(times):
        for kind, values in series.items():
            v = values[i] if i < len(values) else None
            if v is not None:
                bucket = daily[t[:10]]
                bucket[kind] = max(bucket.get(kind, 0.0), float(v))
    per_month: dict[tuple[int, int], list[float]] = defaultdict(list)
    for day, kinds in daily.items():
        per_month[(int(day[:4]), int(day[5:7]))].append(sum(kinds.values()))
    return month_means((y, m, sum(v) / len(v)) for (y, m), v in per_month.items())


def visitor_tariff(kind: str, tariff: Mapping[str, str] | None) -> dict[str, Any] | None:
    """Свойства участка уличной парковки: зона, можно ли гостю, €/ч и максимум часов. None — не наш тип участка."""
    if kind not in STREET_ZONES:
        return None
    zone, visitor = STREET_ZONES[kind]
    hourly = tariff is not None and tariff.get("TIPUS_FRACCIO") == "1"
    price = float(tariff["IMPORT_FRACCIO"]) if hourly and tariff else None
    max_h = int(tariff["TEMPS_MAXIM"]) if hourly and tariff else None
    return {"zone": zone, "visitor": "yes" if visitor and price is not None else "no", "price_eur_h": price,
            "max_h": max_h}  # fmt: skip


def severity(victimization: str | None) -> str:
    """Тяжесть по Descripcio_victimitzacio ГУ: «Mort…» → fatal, «Ferit greu…» → serious, иначе minor."""
    text = (victimization or "").lower()
    if text.startswith("mort"):
        return "fatal"
    return "serious" if "greu" in text else "minor"
