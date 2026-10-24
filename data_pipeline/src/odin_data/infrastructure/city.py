"""Городские слои -> строки city_points: (dataset, id, name, props, valid_from, valid_to, geom_ewkb)."""

import csv
import io
import json
from collections.abc import Iterator
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

import shapely

from odin_data.infrastructure.db import ewkb, jdump
from odin_data.infrastructure.geo import lonlat_to_utm

Row = tuple[str, str, str | None, str, datetime | None, datetime | None, str]
MADRID = ZoneInfo("Europe/Madrid")


def _dt(text: str | None) -> datetime | None:
    if not text or not text.strip():
        return None
    try:
        return (
            datetime.fromisoformat(text.strip()).replace(tzinfo=MADRID)
            if "+" not in text
            else datetime.fromisoformat(text)
        )
    except ValueError:
        return None


def bcn_record_point(rec: dict[str, Any]) -> tuple[float, float] | None:
    for a in sorted(rec.get("addresses") or [], key=lambda a: not a.get("main_address")):
        pts = (a.get("location_25831") or {}).get("geometries") or []
        if pts:
            x, y = pts[0]["coordinates"]
            return float(x), float(y)
    return None


def wifi(records: list[dict[str, Any]]) -> Iterator[Row]:
    for r in records:
        if (p := bcn_record_point(r)) is not None:
            yield "wifi", str(r["register_id"]), r.get("name"), jdump({}), None, None, ewkb(shapely.Point(*p))


def playground(records: list[dict[str, Any]]) -> Iterator[Row]:
    for r in records:
        try:
            pt = shapely.Point(float(r["x_etrs89"]), float(r["y_etrs89"]))
        except (KeyError, ValueError):
            continue
        props = {
            "type": r.get("tipus"),
            "age": r.get("area_joc_tipus_edat_nom"),
            "area_m2": r.get("area_joc_superficie_m2"),
        }
        yield "playground", f"{r['area_joc_id']}", r.get("espai_verd_nom"), jdump(props), None, None, ewkb(pt)


def construction(records: list[dict[str, Any]]) -> Iterator[Row]:
    for r in records:
        if not r.get("geometria_etrs89"):
            continue
        props = {k: r.get(k) for k in ("tipusobra", "estat", "titol", "ubicacio")}
        yield ("construction", r["codi"], r.get("titol"), jdump(props), _dt(r.get("data_inici")), _dt(r.get("data_fi")),
               ewkb(shapely.from_wkt(r["geometria_etrs89"])))  # fmt: skip


def event(records: list[dict[str, Any]]) -> Iterator[Row]:
    for r in records:
        pt = bcn_record_point(r)
        if pt is None:
            continue
        dates = r.get("dates") or {}
        start = _dt(dates.get("start") or r.get("start_date"))
        end = _dt(dates.get("end") or r.get("end_date")) or start
        place = (next(iter(r.get("addresses") or []), None) or {}).get("place")
        yield ("event", str(r["register_id"]), r.get("name"), jdump({"place": place}), start, end,
               ewkb(shapely.Point(*pt)))  # fmt: skip


def bicing(gbfs: dict[str, Any]) -> Iterator[Row]:
    for st in gbfs["data"]["stations"]:
        x, y = lonlat_to_utm(st["lon"], st["lat"])
        props = {"capacity": st.get("capacity"), "type": st.get("physical_configuration")}
        yield "bicing", str(st["station_id"]), st.get("name"), jdump(props), None, None, ewkb(shapely.Point(x, y))


def air_station(csv_text: str) -> Iterator[Row]:
    seen: dict[str, dict[str, str]] = {}
    for r in csv.DictReader(io.StringIO(csv_text)):
        seen.setdefault(r["Estacio"], r)
    for sid, r in seen.items():
        x, y = lonlat_to_utm(float(r["Longitud"]), float(r["Latitud"]))
        props = {"eoi": r["codi_eoi"], "class": f"{r['Clas_1']}/{r['Clas_2']}", "address": r["ubicacio"]}
        yield "air_station", sid, r["nom_cabina"], jdump(props), None, None, ewkb(shapely.Point(x, y))


def hut(csv_text: str) -> Iterator[Row]:
    """Habitatges d'ús turístic: одна строка = одна лицензия (HUT); id — номер expediente."""
    for r in csv.DictReader(io.StringIO(csv_text)):
        try:
            x, y = lonlat_to_utm(float(r["LONGITUD_X"]), float(r["LATITUD_Y"]))
        except (KeyError, ValueError):
            continue
        street = f"{r['TIPUS_CARRER']} {r['CARRER']} {r['NUM1']}".strip()
        props = {"registry": r["NUMERO_REGISTRE_GENERALITAT"] or None, "places": _int(r["NUMERO_PLACES"]),
                 "district": r["NOM_DISTRICTE"], "neighborhood": r["NOM_BARRI"]}  # fmt: skip
        yield "hut", r["N_EXPEDIENT"], street, jdump(props), None, None, ewkb(shapely.Point(x, y))


def _int(text: str | None) -> int | None:
    return int(text) if text and text.strip().isdigit() else None


def ev_charging(doc: dict[str, Any]) -> Iterator[Row]:
    for loc in doc["locations"]:
        c = loc["coordinates"]
        x, y = lonlat_to_utm(c["longitude"], c["latitude"])
        props = {"access": loc.get("access_restriction"), "stations": len(loc.get("stations") or []),
                 "brand": loc.get("network_brand_name")}  # fmt: skip
        yield (
            "ev_charging",
            str(loc["id"]),
            (loc.get("address") or {}).get("address_string"),
            jdump(props),
            None,
            None,
            ewkb(shapely.Point(x, y)),
        )


def load_json(path: Any) -> Any:
    return json.loads(path.read_bytes().decode("utf-8-sig"))
