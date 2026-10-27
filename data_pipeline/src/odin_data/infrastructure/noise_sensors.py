"""Сеть датчиков шума Барселоны (Open Data BCN): станции и почасовые LAeq,1h по полугодиям.

Почасовые архивы — 1–3 МБ за полугодие. Есть 2017 — год фасадной карты шума (сверка год к году) и 2023 —
свежий контроль: за 6 лет город поменялся (суперкварталы, ночная жизнь), карта — нет.
"""

import csv
import zipfile
from dataclasses import dataclass
from pathlib import Path

import duckdb

from odin_data.domain.noise_check import lden
from odin_data.infrastructure.http import download

BASE = "https://opendata-ajuntament.barcelona.cat/data/dataset"
STATIONS_URL = f"{BASE}/cbecfbef-c925-4838-94ff-0c88e7a7b5f5/resource/f4562942-1fd8-48fb-9e9d-d41088f97a03/download"
HOURLY_URL = BASE + "/919d1ce6-6d42-4feb-b2db-3a68ff065b7c/resource/{}/download"
HALF_YEARS = {  # год -> ресурсы архивов «XarxaSoroll_EqMonitor_Dades_1Hora» за 1-е и 2-е полугодие
    2017: ("cb749e81-1a82-4b23-a60b-c344f24f90f6", "f324dc46-d833-42ce-946c-15e7f4b38a42"),
    2023: ("1268fd4b-4443-46c3-b1b0-f357fdfd9fe9", "567f2f2c-bb75-4072-b8a2-4d5c5398deb5"),
}
MIN_HOURS = 4380  # полгода данных: иначе годовое среднее смещено сезоном
# Энергетическое среднее по часам местного времени: день 7–19, вечер 19–23, ночь 23–7. Сбойные значения вне 20–130 дБ.
LEVELS_SQL = """
WITH m AS (
  SELECT CAST(Id_Instal AS VARCHAR) id, CAST(split_part(CAST(Hora AS VARCHAR), ':', 1) AS INT) h, Nivell_LAeq_1h l
  FROM read_csv(?, header = true) WHERE Nivell_LAeq_1h BETWEEN 20 AND 130
)
SELECT id, 10 * log10(avg(CASE WHEN h BETWEEN 7 AND 18 THEN pow(10, l / 10) END)),
  10 * log10(avg(CASE WHEN h BETWEEN 19 AND 22 THEN pow(10, l / 10) END)),
  10 * log10(avg(CASE WHEN h >= 23 OR h < 7 THEN pow(10, l / 10) END)), count(*)
FROM m GROUP BY id HAVING count(*) >= ?"""


@dataclass(frozen=True)
class Station:
    id: str
    lat: float
    lon: float
    kind: str  # Font: TRÀNSIT, OCI (досуг), ZONA DE VIANANTS, ...
    address: str


def stations(cache: Path) -> dict[str, Station]:
    path = download(STATIONS_URL, cache / "stations.csv")
    with path.open(encoding="utf-8-sig") as fh:
        return {
            r["Id_Instal"]: Station(r["Id_Instal"], float(r["Latitud"]), float(r["Longitud"]), r["Font"],
                                    f"{r['Tipus_Via']} {r['Nom_Carrer']} {r['Num_Carrer']}".strip())
            for r in csv.DictReader(fh)
        }  # fmt: skip


def yearly_levels(cache: Path, year: int) -> dict[str, dict[str, float]]:
    """Ld/Le/Ln/Lden и число часов по станциям, у которых за год ≥ MIN_HOURS часов данных."""
    folder = cache / str(year)
    for rid in HALF_YEARS[year]:
        with zipfile.ZipFile(download(HOURLY_URL.format(rid), cache / f"{year}_{rid[:8]}.zip")) as zf:
            zf.extractall(folder)  # только CSV; zipfile сам отсекает абсолютные пути и «..»
    rows = duckdb.connect().execute(LEVELS_SQL, [str(folder / "*.csv"), MIN_HOURS]).fetchall()
    return {
        sid: {"ld": ld, "le": le, "ln": ln, "lden": lden(ld, le, ln), "hours": hours}
        for sid, ld, le, ln, hours in rows
        if None not in (ld, le, ln)
    }
