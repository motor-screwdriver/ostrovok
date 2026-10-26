"""Разбор ответов внешних источников env-mcp (чистые функции; нестандартная схема → ValueError/None, не падение)."""

import math
from collections import defaultdict
from typing import Any

POLLUTANTS = {"NO2": "no2", "PM10": "pm10", "PM2.5": "pm25", "O3": "o3", "SO2": "so2"}
OPEN_METEO_FIELDS = {
    "nitrogen_dioxide": "no2",
    "pm10": "pm10",
    "pm2_5": "pm25",
    "ozone": "o3",
    "sulphur_dioxide": "so2",
}
OPENAQ_PARAMS = {"no2", "pm10", "pm25", "o3", "so2"}
KM_PER_DEG = 111_320.0
TROPICAL_NIGHT_C = 20.0  # «тропическая ночь» AEMET/Meteocat: минимум суток не ниже 20 °C — без кондиционера душно


def flat_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    # ponytail: плоская аппроксимация — на масштабе города (десятки км) ошибка < 0.5%
    dy = (lat2 - lat1) * KM_PER_DEG
    dx = (lon2 - lon1) * KM_PER_DEG * math.cos(math.radians((lat1 + lat2) / 2))
    return math.hypot(dx, dy)


def _num(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) and f >= 0 else None


def parse_open_meteo_air(data: Any) -> dict[str, float | None]:
    cur = data.get("current") if isinstance(data, dict) else None
    if not isinstance(cur, dict):
        raise ValueError("Open-Meteo: нет блока current")
    return {name: _num(cur.get(src)) for src, name in OPEN_METEO_FIELDS.items()}


def _latest_hour(row: dict[str, Any]) -> tuple[int, float] | None:
    for h in range(24, 0, -1):
        v = _num(row.get(f"h{h:02d}"))
        if v is not None:
            return h, v
    return None


def parse_xvpca(rows: Any, lat: float, lon: float, max_km: float = 15.0) -> dict[str, Any]:
    """Ближайшая станция XVPCA с данными: {station, distance_m, no2, pm10, pm25, o3, so2}."""
    if not isinstance(rows, list):
        raise ValueError("XVPCA: ожидался список")
    best: dict[str, dict[str, tuple[str, int, float]]] = defaultdict(
        dict
    )  # станция → загрязнитель → (дата, час, значение)
    meta: dict[str, tuple[str, float]] = {}
    for row in rows:
        name = POLLUTANTS.get(str(row.get("contaminant")))
        la, lo, hour = _num(row.get("latitud")), _num(row.get("longitud")), _latest_hour(row)
        if not name or la is None or lo is None or hour is None or row.get("unitats") != "ug/m3":
            continue
        station, stamp = str(row.get("nom_estacio")), str(row.get("data"))
        meta[station] = (station, flat_distance_m(lat, lon, la, lo))
        if name not in best[station] or (stamp, hour[0]) > best[station][name][:2]:
            best[station][name] = (stamp, hour[0], hour[1])
    if not best:
        raise ValueError("XVPCA: нет подходящих измерений")
    nearest = min(best, key=lambda s: meta[s][1])
    if meta[nearest][1] > max_km * 1000:
        raise ValueError(f"XVPCA: ближайшая станция дальше {max_km:.0f} км")
    vals = {n: best[nearest][n][2] if n in best[nearest] else None for n in OPEN_METEO_FIELDS.values()}
    return {
        "station": nearest,
        "distance_m": round(meta[nearest][1]),
        "measured_at": max(v[0] for v in best[nearest].values()),
        **vals,
    }


def parse_openaq(locations: Any, latest: dict[int, Any]) -> dict[str, Any]:
    """locations — /v3/locations (с sensors), latest — {id: /v3/locations/{id}/latest}. Ближайшая станция с данными."""
    if not isinstance(locations, dict):
        raise ValueError("OpenAQ: неожиданная схема")
    for loc in locations.get("results") or []:
        sensors = {s["id"]: str(s.get("parameter", {}).get("name", "")).lower() for s in loc.get("sensors") or []}
        vals: dict[str, float | None] = dict.fromkeys(OPEN_METEO_FIELDS.values())
        for m in (latest.get(loc["id"]) or {}).get("results") or []:
            name, value = sensors.get(m.get("sensorsId")), _num(m.get("value"))
            if name in OPENAQ_PARAMS and value is not None:
                vals[name] = value
        if any(v is not None for v in vals.values()):
            return {"station": loc.get("name"), "distance_m": loc.get("distance"), **vals}
    raise ValueError("OpenAQ: нет станций с данными рядом")


def climate_months(daily: Any, years: int) -> list[dict[str, Any]]:
    d = daily.get("daily") if isinstance(daily, dict) else None
    if not isinstance(d, dict) or not d.get("time"):
        raise ValueError("Open-Meteo Archive: нет daily")
    acc: dict[int, dict[str, float]] = defaultdict(lambda: {"t": 0.0, "n": 0.0, "rain": 0.0, "sunny": 0.0, "hot": 0.0})
    tmin = d.get("temperature_2m_min")  # старые кэши архива без минимума — «душные ночи» не считаем
    for i, day in enumerate(d["time"]):
        m, t = int(day[5:7]), _signed(d["temperature_2m_mean"][i])
        sun, light = _num(d["sunshine_duration"][i]), _num(d["daylight_duration"][i])
        a = acc[m]
        if t is not None:
            a["t"], a["n"] = a["t"] + t, a["n"] + 1
        a["rain"] += _num(d["precipitation_sum"][i]) or 0.0
        a["sunny"] += 1.0 if sun is not None and light and sun >= 0.6 * light else 0.0
        a["hot"] += 1.0 if tmin and (low := _signed(tmin[i])) is not None and low >= TROPICAL_NIGHT_C else 0.0
    return [
        {
            "month": m,
            "temp_c": round(a["t"] / a["n"], 1) if a["n"] else None,
            "sunny_days": round(a["sunny"] / years, 1),
            "precip_mm": round(a["rain"] / years, 1),
            **({"tropical_nights": round(a["hot"] / years, 1)} if tmin else {}),
        }
        for m, a in sorted(acc.items())
    ]


def _signed(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def sea_months(hourly: Any, threshold_c: float) -> tuple[list[dict[str, Any]], list[int]]:
    h = hourly.get("hourly") if isinstance(hourly, dict) else None
    if not isinstance(h, dict) or not h.get("time"):
        raise ValueError("Open-Meteo Marine: нет hourly")
    sums: dict[int, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for stamp, v in zip(h["time"], h["sea_surface_temperature"], strict=False):
        t = _signed(v)
        if t is not None:
            s = sums[int(stamp[5:7])]
            s[0], s[1] = s[0] + t, s[1] + 1
    if not sums:
        raise ValueError("Open-Meteo Marine: нет значений (точка не у моря?)")
    months: list[dict[str, Any]] = [{"month": m, "temp_c": round(s[0] / s[1], 1)} for m, s in sorted(sums.items())]
    return months, [x["month"] for x in months if x["temp_c"] >= threshold_c]


BATHING_CLASSES = ("excellent", "good", "sufficient", "poor")


def bathing_quality(features: Any, lat: float, lon: float) -> dict[str, Any]:
    """EEA ArcGIS /query: ближайшее КЛАССИФИЦИРОВАННОЕ место купания → {beach, quality, distance_m}.

    «Not classified» и пустой статус пропускаются (иначе ближайший пляж без класса дал бы «unknown»).
    """
    best = None
    for f in (features.get("features") if isinstance(features, dict) else None) or []:
        a = f.get("attributes", {})
        if _signed(a.get("latitude")) is None or _signed(a.get("longitude")) is None:
            continue
        if str(a.get("qualityStatus", "")).strip().lower() not in BATHING_CLASSES:
            continue
        dist = flat_distance_m(lat, lon, float(a["latitude"]), float(a["longitude"]))
        if best is None or dist < best[0]:
            best = (dist, a)
    if best is None:
        raise ValueError("EEA: рядом нет классифицированных мест купания")
    return {
        "beach": str(best[1].get("bathingWaterName", "")).strip(),
        "distance_m": round(best[0]),
        "quality": str(best[1]["qualityStatus"]).strip().lower(),
    }
