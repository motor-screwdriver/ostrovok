"""env-mcp: воздух (Open-Meteo, XVPCA, OpenAQ), климат, температура моря, вода на пляже (EEA)."""

from datetime import timedelta
from typing import Any

from odin_mcp.application.common import envelope, number
from odin_mcp.application.ports import Cached, Deps, Handler
from odin_mcp.domain import parse_env
from odin_mcp.domain.eaqi import eaqi
from odin_mcp.domain.geometry import cell_center
from odin_mcp.domain.model import Envelope, ToolFailure

OPEN_METEO_AIR = "https://air-quality-api.open-meteo.com/v1/air-quality"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
MARINE = "https://marine-api.open-meteo.com/v1/marine"
SODA_AIR = "https://analisi.transparenciacatalunya.cat/resource/tasf-thgu.json"
OPENAQ = "https://api.openaq.org/v3"
# слой точек сезона {season}: у EEA есть отдельный MapServer на каждый год (общий BathingWater_Dyna_WM застрял на 2022)
EEA_BATHING = "https://water.discomap.eea.europa.eu/arcgis/rest/services/BathingWater/BathingWater_Dyna_WM_{season}/MapServer/3/query"
BATHING_SEASONS, BATHING_MAX_M, BATHING_QUERY_M = 4, 5000.0, 20000
HOUR, DAY = 3600.0, 86400.0
CLIMATE_YEARS = 10
AREA_CELL_DEG = 0.05  # ~5 км: климат и температура моря — признаки района, ERA5/Marine всё равно грубее (0.1–0.25°)


def _bad_schema(source: str, exc: Exception) -> ToolFailure:
    return ToolFailure("source_unavailable", f"{source}: неожиданный ответ ({exc})")


def _air_envelope(source: str, vals: dict[str, Any], cached: Cached, evidence: dict[str, Any]) -> Envelope:
    pollutants = {k: vals.get(k) for k in ("no2", "pm25", "pm10", "o3", "so2")}
    scored = eaqi(pollutants)
    if scored is None:
        raise ToolFailure("not_found", f"{source}: нет концентраций для расчёта индекса")
    index, category = scored
    result = {
        "category": category,
        "index": index,
        "no2": pollutants["no2"],
        "pm25": pollutants["pm25"],
        "pm10": pollutants["pm10"],
        "station": vals.get("station"),
        "distance_m": vals.get("distance_m"),
    }
    return envelope(
        result,
        source,
        cached.version,
        "official_dataset",
        {**evidence, "stale_cache": cached.stale, "eaqi": "EEA, максимум по загрязнителям"},
    )


async def _open_meteo_air(d: Deps, lat: float, lon: float) -> Envelope:
    params = {
        "latitude": round(lat, 3),
        "longitude": round(lon, 3),
        "timezone": "UTC",
        "current": "pm10,pm2_5,nitrogen_dioxide,ozone,sulphur_dioxide,european_aqi",
    }
    got = await d.sources.get_json("open_meteo", OPEN_METEO_AIR, params, ttl_s=HOUR)
    try:
        vals = parse_env.parse_open_meteo_air(got.data)
    except ValueError as exc:
        raise _bad_schema("open_meteo", exc) from exc
    return _air_envelope("open_meteo", vals, got, {"model_aqi": got.data["current"].get("european_aqi")})


async def _xvpca_air(d: Deps, lat: float, lon: float) -> Envelope:
    since = (d.now() - timedelta(days=3)).strftime("%Y-%m-%dT00:00:00")
    params = {"$where": f"codi_comarca='13' AND data >= '{since}'", "$order": "data DESC", "$limit": 8000}
    got = await d.sources.get_json("xvpca", SODA_AIR, params, ttl_s=HOUR)
    try:
        vals = parse_env.parse_xvpca(got.data, lat, lon)
    except ValueError as exc:
        raise ToolFailure("not_found", str(exc)) from exc
    return _air_envelope("xvpca", vals, got, {"measured_at": vals["measured_at"], "dataset": "tasf-thgu"})


async def _openaq_air(d: Deps, lat: float, lon: float) -> Envelope:
    key = d.keys.get("openaq")
    if not key:
        raise ToolFailure("source_unavailable", "OpenAQ: нет ключа OPENAQ_API_KEY")
    headers = {"X-API-Key": key}
    params = {"coordinates": f"{lat:.4f},{lon:.4f}", "radius": 10000, "limit": 5}
    locs = await d.sources.get_json("openaq", f"{OPENAQ}/locations", params, ttl_s=DAY, headers=headers)
    ids = [
        loc["id"] for loc in (locs.data.get("results") if isinstance(locs.data, dict) else None) or [] if "id" in loc
    ]
    latest = {
        i: (await d.sources.get_json("openaq", f"{OPENAQ}/locations/{i}/latest", ttl_s=HOUR, headers=headers)).data
        for i in ids
    }
    try:
        vals = parse_env.parse_openaq(locs.data, latest)
    except ValueError as exc:
        raise ToolFailure("not_found", str(exc)) from exc
    return _air_envelope("openaq", vals, locs, {})


async def air_quality(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    fn = {"xvpca": _xvpca_air, "openaq": _openaq_air, "open_meteo": _open_meteo_air}[args["source"]]
    return await fn(d, u.lat, u.lon)


async def climate_monthly(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    year, (lat, lon) = d.now().year, cell_center(u.lat, u.lon, AREA_CELL_DEG)
    params = {
        "latitude": lat,
        "longitude": lon,
        "timezone": "Europe/Madrid",
        "start_date": f"{year - CLIMATE_YEARS}-01-01",
        "end_date": f"{year - 1}-12-31",
        "daily": "temperature_2m_mean,temperature_2m_min,precipitation_sum,sunshine_duration,daylight_duration",
    }
    got = await d.sources.get_json("open_meteo_archive", ARCHIVE, params, ttl_s=90 * DAY)
    try:
        months = parse_env.climate_months(got.data, CLIMATE_YEARS)
    except (ValueError, KeyError, IndexError) as exc:
        raise _bad_schema("open_meteo_archive", exc) from exc
    return envelope(
        {"months": months},
        "open_meteo_archive",
        got.version,
        "official_dataset",
        {
            "years": f"{year - CLIMATE_YEARS}-{year - 1}",
            "sunny_day": "солнце ≥ 60% светового дня",
            "tropical_night": "минимум суток ≥ 20 °C",
            "cell_deg": AREA_CELL_DEG,
            "cell_center": [lat, lon],
            "stale_cache": got.stale,
        },
    )


async def sea_temp_monthly(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    threshold = number(args, "threshold_c", 21.0)
    year, (lat, lon) = d.now().year, cell_center(u.lat, u.lon, AREA_CELL_DEG)
    params = {
        "latitude": lat,
        "longitude": lon,
        "timezone": "UTC",
        "hourly": "sea_surface_temperature",
        "start_date": f"{year - 5}-01-01",
        "end_date": f"{year - 1}-12-31",
    }
    got = await d.sources.get_json("open_meteo_marine", MARINE, params, ttl_s=90 * DAY)
    try:
        months, warm = parse_env.sea_months(got.data, threshold)
    except (ValueError, KeyError, IndexError) as exc:
        raise _bad_schema("open_meteo_marine", exc) from exc
    result = {"months": months, "warm_months": warm, "warm_count": len(warm)}
    return envelope(
        result,
        "open_meteo_marine",
        got.version,
        "official_dataset",
        {
            "threshold_c": threshold,
            "years": f"{year - 5}-{year - 1}",
            "cell_deg": AREA_CELL_DEG,
            "cell_center": [lat, lon],
            "stale_cache": got.stale,
        },
    )


async def _eea_season(d: Deps, u_lat: float, u_lon: float, year: int) -> tuple[Any, bool]:
    """(ответ слоя точек за сезон year, из протухшего кэша ли). Запрос на ячейку 0.1° общий для всех отелей."""
    lat, lon = cell_center(u_lat, u_lon, 0.1)
    params = {
        "f": "json",
        "where": "1=1",
        "geometry": f"{lon},{lat}",
        "geometryType": "esriGeometryPoint",
        "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects",
        "distance": BATHING_QUERY_M,
        "units": "esriSRUnit_Meter",
        "outFields": "bathingWaterName,latitude,longitude,qualityStatus",
        "returnGeometry": "false",
    }
    got = await d.sources.get_json("eea_bathing", EEA_BATHING.format(season=year), params, ttl_s=30 * DAY)
    return got.data, got.stale


async def bathing_water(d: Deps, args: dict[str, Any]) -> Envelope:
    """Качество воды у ближайшего пляжа ≤ 5 км за самый свежий сезон EEA; нет пляжа — quality=null (не значение)."""
    u, last = await d.store.unit(args["unit_id"]), d.now().year - 1
    tried: list[int] = []
    stale_any = False
    for season in range(last, last - BATHING_SEASONS, -1):  # сезон N публикуется в N+1: идём от свежего к старому
        try:
            data, stale = await _eea_season(d, u.lat, u.lon, season)
        except ToolFailure as failure:
            if failure.code != "not_found":
                raise
            continue
        tried.append(season)
        stale_any = stale_any or stale
        try:
            found = parse_env.bathing_quality(data, u.lat, u.lon)
        except ValueError:
            continue  # слой сезона пуст или не отвечает ошибкой ArcGIS — пробуем предыдущий
        if found["distance_m"] <= BATHING_MAX_M and found["quality"]:
            age = d.now().year - season
            evidence: dict[str, Any] = {
                "radius_m": BATHING_MAX_M,
                "season_age_years": age,
                "outdated": age >= 2,
                "stale_cache": stale,
            }
            result = {**found, "season": season}
            return envelope(result, "eea_bathing", str(season), "official_dataset", evidence)
    result = {"quality": None, "beach": None, "season": None, "distance_m": None}
    evidence = {
        "radius_m": BATHING_MAX_M,
        "reason": f"нет места купания EEA в {BATHING_MAX_M / 1000:.0f} км",
        "seasons_tried": tried,
        "stale_cache": stale_any,
    }
    return envelope(result, "eea_bathing", str(last), "official_dataset", evidence)


TOOLS: dict[str, Handler] = {
    "env.air_quality": air_quality,
    "env.climate_monthly": climate_monthly,
    "env.sea_temp_monthly": sea_temp_monthly,
    "env.bathing_water": bathing_water,
}
