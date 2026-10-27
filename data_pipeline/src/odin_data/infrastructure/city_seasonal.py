"""Сезонные слои с помесячным рядом (props.by_month, 12 значений с января) — для дат поездки.

cruise_month — круизные пассажиры Порта Барселоны по месяцам (среднее по годам, тыс.), точка у монумента Колумба:
отсюда лайнерные толпы идут по Рамбле в Старый город. pollen_month — пыльца CAMS Europe (Open-Meteo) по Барселоне:
среднее за месяц суммы дневных максимумов злаков, оливы, берёзы, ольхи, полыни и амброзии (платана и кипарисовых в
модели нет). По одной точке на слой: признак читает её через geo.nearest.
"""

import csv
import io
from collections import defaultdict
from collections.abc import Iterable, Iterator
from typing import Any

import shapely

from odin_data.domain.city_stats import daily_pollen_months, month_means
from odin_data.infrastructure.city import Row
from odin_data.infrastructure.db import ewkb, jdump
from odin_data.infrastructure.geo import lonlat_to_utm

CRUISE_VESSEL = "Passatge"  # тип судна «Passatge» в статистике порта — круизы (паромы — «Transbordadors»)
CRUISE_POINT = (2.1778, 41.3758)  # монумент Колумба (Drassanes): вход лайнерных групп на Рамблу
POLLEN_POINT = (2.17, 41.39)
POLLEN_KINDS = ("grass_pollen", "olive_pollen", "birch_pollen", "alder_pollen", "mugwort_pollen", "ragweed_pollen")


def _point(lon: float, lat: float) -> str:
    return ewkb(shapely.Point(*lonlat_to_utm(lon, lat)))


def cruise_months(csv_texts: Iterable[str]) -> tuple[list[float | None], list[int]]:
    """CSV «trafic_passatgers_YYYY» → (тыс. круизных пассажиров по месяцам, среднее по годам; годы)."""
    totals: dict[tuple[int, int], float] = defaultdict(float)
    for text in csv_texts:
        for r in csv.DictReader(io.StringIO(text)):
            if r.get("ESC Tipus vaixell DESC") != CRUISE_VESSEL:
                continue
            ym = r.get("MAN Mes Servei ID") or ""  # «202501»; «MAN Mes Any Servei ID» — номер месяца без года
            try:
                year, month, n = int(ym[:4]), int(ym[4:6]), float(r.get("MAN PAR Passatgers") or 0)
            except ValueError:
                continue
            totals[(year, month)] += n
    months = month_means((y, m, n / 1000) for (y, m), n in totals.items())
    return months, sorted({y for y, _ in totals})


def cruise_rows(csv_texts: Iterable[str]) -> Iterator[Row]:
    by_month, years = cruise_months(csv_texts)
    known = [v for v in by_month if v is not None]
    if not known:
        return
    props = {"by_month": by_month, "mean_k": round(sum(known) / len(known), 1), "years": f"{years[0]}-{years[-1]}"}
    yield "cruise_month", "port_bcn", "Port de Barcelona", jdump(props), None, None, _point(*CRUISE_POINT)


def pollen_rows(doc: dict[str, Any], years: str) -> Iterator[Row]:
    hourly = doc.get("hourly") or {}
    by_month = daily_pollen_months(list(hourly.get("time") or []), {k: hourly.get(k) or [] for k in POLLEN_KINDS})
    known = [v for v in by_month if v is not None]
    if not known:
        return
    peak = max(range(12), key=lambda i: by_month[i] or 0.0) + 1
    props = {"by_month": by_month, "mean": round(sum(known) / len(known), 1), "peak_month": peak, "years": years}
    yield "pollen_month", "cams_bcn", "Barcelona (CAMS Europe)", jdump(props), None, None, _point(*POLLEN_POINT)
