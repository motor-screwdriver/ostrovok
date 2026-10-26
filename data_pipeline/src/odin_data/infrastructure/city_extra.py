"""Дополнительные городские слои -> строки city_points (формат — как в city.py).

ДТП с пешеходами, уличная парковка, пешеходные улицы, сводки пляжей (Generalitat), скорость интернета (Ookla),
перепись помещений первых этажей (открыто 24 ч, ночной досуг).
"""

import csv
import io
import re
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import duckdb
import shapely
from pyogrio.raw import read

from odin_data.domain.city_stats import FLAGS, BeachReport, severity, visitor_tariff
from odin_data.infrastructure.city import Row
from odin_data.infrastructure.db import ewkb, jdump
from odin_data.infrastructure.geo import lonlat_to_utm
from odin_data.infrastructure.http import SourceUnavailable

OOKLA = (
    "https://ookla-open-data.s3.amazonaws.com/parquet/performance/type={kind}/year={year}/quarter={q}/"
    "{year}-{month:02d}-01_performance_{kind}_tiles.parquet"
)
_DATE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})")
# Вид деятельности переписи, который сам по себе — ночной досуг (флаг SN_Oci_Nocturn стоит не у всех таких мест)
NIGHTLIFE = re.compile(r"bars musicals|discoteques|bars especials amb actuaci", re.IGNORECASE)


def _float(text: str | None) -> float | None:
    try:
        return float(str(text).strip()) if text not in (None, "", "N/A") else None
    except ValueError:
        return None


def pedestrian_accidents(files: Iterable[tuple[int, str]]) -> Iterator[Row]:
    """ДТП с пострадавшим пешеходом (одна строка на expediente): CSV «persones» Гвардии Урбаны за несколько лет."""
    seen: set[str] = set()
    for year, text in files:
        for r in csv.DictReader(io.StringIO(text)):
            exp = (r.get("Numero_expedient") or "").strip()
            if r.get("Descripcio_tipus_persona") != "Vianant" or not exp or exp in seen:
                continue
            lon, lat = _float(r.get("Longitud_WGS84")), _float(r.get("Latitud_WGS84"))
            if lon is None or lat is None or not (40 < lat < 43 and 1 < lon < 4):
                continue
            seen.add(exp)
            props = {"pedestrian": "yes", "year": year, "severity": severity(r.get("Descripcio_victimitzacio"))}
            point = ewkb(shapely.Point(*lonlat_to_utm(lon, lat)))
            yield "accident", exp, r.get("Nom_carrer"), jdump(props), None, None, point


def street_parking(trams_csv: str, tariffs_csv: str) -> Iterator[Row]:
    """Участки регулируемой парковки BSM (синяя/зелёная зона) с ценой для гостя; геометрия — отрезок участка."""
    tariffs = {r["ID_TARIFA"]: r for r in csv.DictReader(io.StringIO(tariffs_csv))}
    for r in csv.DictReader(io.StringIO(trams_csv)):
        props = visitor_tariff(r["TIPUS_TRAM"], tariffs.get(r["ID_TARIFA"]))
        x0, y0, x1, y1 = (_float(r[k]) for k in ("UTM_IX", "UTM_IY", "UTM_FX", "UTM_FY"))
        if props is None or None in (x0, y0, x1, y1):
            continue
        props["places"] = int(r["PLACES"]) if (r.get("PLACES") or "").isdigit() else None
        line = shapely.LineString([(x0, y0), (x1, y1)])
        yield "street_parking", r["ID_TRAM"], r.get("ADREÇA"), jdump(props), None, None, ewkb(line)


def car_free_streets(path: Path, kind: str) -> Iterator[Row]:
    """Shapefile (zip) BCN улиц без моторного транспорта / с приоритетом пешехода, уже в EPSG:25831."""
    meta, _, geoms, data = read(f"/vsizip/{path}")
    cols = dict(zip(meta["fields"], data, strict=True))
    for i, w in enumerate(geoms):
        g = shapely.from_wkb(w)
        if g is None or g.is_empty:
            continue
        sid = f"{kind}:{cols['ID'][i]}"
        yield "car_free_street", sid, str(cols["TOOLTIP"][i] or "") or None, jdump({"kind": kind}), None, None, ewkb(g)


def beach_reports(records: Iterable[dict[str, Any]]) -> Iterator[BeachReport]:
    """Сводки «Estat de les platges»: coordenada_x/coordenada_y в наборе — широта/долгота (а не UTM)."""
    for r in records:
        m = _DATE.match(r.get("estat_data") or "")
        a, b = _float(r.get("coordenada_x")), _float(r.get("coordenada_y"))
        if not m or a is None or b is None:
            continue
        lat, lon = (a, b) if a > b else (b, a)
        jelly = (r.get("estat_meduses") or "N/A").strip() not in {"N/A", ""}
        yield BeachReport(r.get("codiplatja") or r["platja"], r["platja"], int(m.group(3)), int(m.group(2)),
                          FLAGS.get((r.get("estat_bandera") or "").strip()), jelly, _float(r.get("temps_maraigua")),
                          lat, lon)  # fmt: skip


def beaches(summary: dict[str, dict[str, Any]]) -> Iterator[Row]:
    for bid, s in summary.items():
        x, y = lonlat_to_utm(s["lon"], s["lat"])
        props = {k: v for k, v in s.items() if k not in {"name", "lat", "lon"}}
        yield "beach_status", bid, s["name"], jdump(props), None, None, ewkb(shapely.Point(x, y))


def ookla_tiles(kind: str, year: int, quarter: int, bbox: tuple[float, float, float, float]) -> Iterator[Row]:
    """Тайлы Ookla (~600 м, zoom 16) внутри bbox: средняя скорость скачивания/отдачи и задержка за квартал."""
    url = OOKLA.format(kind=kind, year=year, q=quarter, month=(quarter - 1) * 3 + 1)
    x0, y0, x1, y1 = bbox
    con = duckdb.connect()
    try:
        con.sql("INSTALL httpfs; LOAD httpfs;")
        rows = con.execute(
            f"""SELECT quadkey, tile_x, tile_y, avg_d_kbps, avg_u_kbps, avg_lat_ms, tests, devices
                FROM read_parquet('{url}') WHERE tile_x BETWEEN ? AND ? AND tile_y BETWEEN ? AND ?""",
            [x0, x1, y0, y1],
        ).fetchall()
    except duckdb.Error as exc:
        raise SourceUnavailable(f"ookla {kind} {year}Q{quarter}: {exc}") from exc
    for qk, lon, lat, down, up, lat_ms, tests, devices in rows:
        props = {"down_mbps": round(down / 1000, 1), "up_mbps": round(up / 1000, 1), "latency_ms": lat_ms,
                 "tests": tests, "devices": devices, "quarter": f"{year}Q{quarter}"}  # fmt: skip
        x, y = lonlat_to_utm(lon, lat)
        yield f"ookla_{kind}", str(qk), None, jdump(props), None, None, ewkb(shapely.Point(x, y))


def premises(csv_text: str) -> Iterator[Row]:
    """Перепись помещений первых этажей BCN: действующие точки с флагом «открыто 24 ч» или ночного досуга."""
    for r in csv.DictReader(io.StringIO(csv_text)):
        if r.get("Nom_Principal_Activitat") != "Actiu":
            continue
        open24 = r.get("SN_Obert24h") == "Si"
        night = r.get("SN_Oci_Nocturn") == "Si" or bool(NIGHTLIFE.search(r.get("Nom_Activitat") or ""))
        x, y = _float(r.get("X_UTM_ETRS89")), _float(r.get("Y_UTM_ETRS89"))
        if not (open24 or night) or x is None or y is None:
            continue
        props = {"open24h": "yes" if open24 else "no", "nightlife": "yes" if night else "no",
                 "activity": r.get("Nom_Activitat")}  # fmt: skip
        yield "premise", r["ID_Global"], r.get("Nom_Local") or None, jdump(props), None, None, ewkb(shapely.Point(x, y))
