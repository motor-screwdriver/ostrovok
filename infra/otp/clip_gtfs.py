"""Вырезать из GTFS Renfe Cercanías (вся Испания, ~270 МБ stop_times) поезда, заходящие в район Барселоны.

Использование: python3 clip_gtfs.py in.zip out.zip. Только стандартная библиотека: поезд берётся целиком,
если хоть одна его остановка внутри BBOX; остальные таблицы урезаются до используемых id.
"""

import csv
import io
import sys
import zipfile

BBOX = (41.20, 1.85, 41.65, 2.40)  # юг, запад, север, восток: Барселона, аэропорт, ближние пригороды


def _rows(z: zipfile.ZipFile, name: str):  # noqa: ANN202
    """Строки с обрезанными пробелами: у Renfe значения добиты пробелами до ширины колонки."""
    reader = csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))
    reader.fieldnames = [f.strip() for f in reader.fieldnames or []]
    return ({k: (v or "").strip() for k, v in r.items()} for r in reader), reader.fieldnames


def _write(out: zipfile.ZipFile, name: str, fields: list[str], rows: list[dict]) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    out.writestr(name, buf.getvalue())


def _inside(r: dict) -> bool:
    lat, lon = float(r["stop_lat"]), float(r["stop_lon"])
    return BBOX[0] <= lat <= BBOX[2] and BBOX[1] <= lon <= BBOX[3]


def _trips_and_times(z: zipfile.ZipFile, local: set[str]) -> tuple[set[str], list[str], list[dict]]:
    """Поезда с остановкой внутри BBOX и все их stop_times (два прохода по большому файлу без хранения всего)."""
    rows, _ = _rows(z, "stop_times.txt")
    trips = {r["trip_id"] for r in rows if r["stop_id"] in local}
    rows, fields = _rows(z, "stop_times.txt")
    return trips, fields, [r for r in rows if r["trip_id"] in trips]


def clip(src: str, dst: str) -> None:
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as out:
        local = {r["stop_id"] for r in _rows(z, "stops.txt")[0] if _inside(r)}
        trips, time_fields, times = _trips_and_times(z, local)
        used_stops = {r["stop_id"] for r in times}
        trip_rows = [r for r in _rows(z, "trips.txt")[0] if r["trip_id"] in trips]
        keep = {
            "stops.txt": ("stop_id", used_stops),
            "routes.txt": ("route_id", {r["route_id"] for r in trip_rows}),
            "calendar.txt": ("service_id", {r["service_id"] for r in trip_rows}),
            "shapes.txt": ("shape_id", {r.get("shape_id", "") for r in trip_rows}),
            "transfers.txt": ("from_stop_id", used_stops),
        }
        for name in z.namelist():
            if name in ("stop_times.txt", "trips.txt"):
                continue
            rows, fields = _rows(z, name)
            rows = list(rows)
            if name in keep:
                col, ids = keep[name]
                rows = [r for r in rows if r.get(col, "") in ids]
            if name == "transfers.txt":  # обе остановки пересадки должны остаться в вырезке
                rows = [r for r in rows if r.get("to_stop_id", "") in used_stops]
            _write(out, name, fields, rows)
        _write(out, "trips.txt", _rows(z, "trips.txt")[1], trip_rows)
        _write(out, "stop_times.txt", time_fields, times)
    print(f"clip_gtfs: stops={len(used_stops)} trips={len(trips)} stop_times={len(times)}")


if __name__ == "__main__":
    clip(sys.argv[1], sys.argv[2])
