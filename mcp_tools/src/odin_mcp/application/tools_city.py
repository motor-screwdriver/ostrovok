"""city-mcp: Open Data BCN (слои city_points), Bicing (GBFS), OpenCellID, Open Charge Map."""

import math
from datetime import date, datetime, timedelta
from typing import Any

from odin_mcp.application.common import envelope, number
from odin_mcp.application.ports import Deps, Handler
from odin_mcp.application.tools_charging import ev_chargers
from odin_mcp.domain import parse_knowledge as pk
from odin_mcp.domain.model import Envelope, Feature, ToolFailure

GBFS = "https://barcelona.publicbikesystem.net/customer/gbfs/v2/en/station_information"
OPENCELLID = "https://opencellid.org/cell/getInArea"
MANY = 200
EVENT_SCAN = 3000  # события фильтруются по датам уже после выборки по радиусу — берём с запасом
HUT_RADIUS_M = 500.0
# Пороги плотности HUT/км² в 500 м — квартили по 200 отелям демо-среза (131 / 318 / 469 на 24.10.2026):
# отели стоят в туристических районах, средняя по городу (~95/км²) дала бы «high» почти всем.
# ponytail: квартили зашиты; при смене региона пересчитать по его отелям.
HUT_LEVELS = ((130.0, "low"), (320.0, "medium"), (470.0, "high"))


async def _layer(d: Deps, dataset: str, x: float, y: float, radius: float, limit: int = MANY) -> list[Feature]:
    flt = {"layer": f"city:{dataset}"}
    if await d.store.dataset_size(flt) == 0:
        raise ToolFailure("source_unavailable", f"слой city:{dataset} не загружен в БД")
    return await d.store.features(flt, x, y, radius, limit)


def _parse_ts(value: Any) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value)) if value else None
    except ValueError:
        return None


def _active(f: Feature, start: date, end: date, *, dated_only: bool = False) -> bool:
    """Запись действует хотя бы один день из [start, end]. Нет дат: стройка — считаем действующей, событие — нет."""
    vf, vt = _parse_ts(f.tags.get("_valid_from")), _parse_ts(f.tags.get("_valid_to"))
    if dated_only and vf is None and vt is None:
        return False
    return (vf is None or vf.date() <= end) and (vt is None or vt.date() >= start)


def _item(f: Feature) -> dict[str, Any]:
    return {
        "name": f.name,
        "distance_m": round(f.distance_m),
        "from": f.tags.get("_valid_from"),
        "to": f.tags.get("_valid_to"),
    }


async def construction_near(d: Deps, args: dict[str, Any]) -> Envelope:
    u, radius = await d.store.unit(args["unit_id"]), number(args, "radius_m", 150)
    today = d.now().date()
    items = [f for f in await _layer(d, "construction", u.x, u.y, radius) if _active(f, today, today)]
    result = {
        "count": len(items),
        "nearest_m": round(items[0].distance_m) if items else None,
        "items": [_item(f) for f in items[:20]],
    }
    return envelope(
        result,
        "bcn_opendata",
        await d.store.source_version("city_construction"),
        "official_dataset",
        {"radius_m": radius, "on": today.isoformat()},
    )


async def events_near(d: Deps, args: dict[str, Any]) -> Envelope:
    u, radius = await d.store.unit(args["unit_id"]), number(args, "radius_m", 1000)
    today = d.now().date()
    try:
        start = date.fromisoformat(args["date_from"]) if args.get("date_from") else today
        end = date.fromisoformat(args["date_to"]) if args.get("date_to") else start + timedelta(days=7)
    except ValueError as exc:
        raise ToolFailure("invalid_input", "date_from/date_to: ожидается YYYY-MM-DD") from exc
    items = [
        f for f in await _layer(d, "event", u.x, u.y, radius, EVENT_SCAN) if _active(f, start, end, dated_only=True)
    ]
    version = await d.store.source_version("city_event")
    return envelope(
        {"count": len(items), "items": [_item(f) for f in items[:20]]},
        "bcn_opendata",
        version,
        "official_dataset",
        {"radius_m": radius, "from": start.isoformat(), "to": end.isoformat()},
    )


async def tourism_intensity(d: Deps, args: dict[str, Any]) -> Envelope:
    """Плотность HUT в радиусе 500 м → low/medium/high/very_high. Нет слоя — source_unavailable, не значение."""
    u = await d.store.unit(args["unit_id"])
    flt, radius = {"layer": "city:hut"}, HUT_RADIUS_M
    if await d.store.dataset_size(flt) == 0:
        raise ToolFailure("source_unavailable", "слой city:hut (Habitatges d'ús turístic) не загружен в БД")
    n = await d.store.count(flt, u.x, u.y, radius)
    density = n / (math.pi * radius**2 / 1e6)
    level = next((name for limit, name in HUT_LEVELS if density < limit), "very_high")
    return envelope(
        {"level": level, "hut_per_km2": round(density, 1)},
        "bcn_opendata",
        await d.store.source_version("city_hut"),
        "official_dataset",
        {"radius_m": radius, "count": n, "thresholds_per_km2": [t for t, _ in HUT_LEVELS]},
    )


async def wifi_hotspots(d: Deps, args: dict[str, Any]) -> Envelope:
    u, radius = await d.store.unit(args["unit_id"]), number(args, "radius_m", 300)
    items = await _layer(d, "wifi", u.x, u.y, radius)
    version = await d.store.source_version("city_wifi")
    return envelope(
        {"count": len(items), "nearest_m": round(items[0].distance_m) if items else None},
        "bcn_opendata",
        version,
        "official_dataset",
        {"radius_m": radius},
    )


async def bike_share(d: Deps, args: dict[str, Any]) -> Envelope:
    u, radius = await d.store.unit(args["unit_id"]), number(args, "radius_m", 300)
    got = await d.sources.get_json("bicing", GBFS, ttl_s=86400.0)
    try:
        dists = pk.parse_gbfs_stations(got.data, u.lat, u.lon)
    except (ValueError, KeyError, TypeError) as exc:
        raise ToolFailure("source_unavailable", f"Bicing: неожиданный ответ ({exc})") from exc
    near = [x for x in dists if x <= radius]
    return envelope(
        {"stations": len(near), "nearest_m": round(dists[0]) if dists else None},
        "bicing_gbfs",
        got.version,
        "official_dataset",
        {"radius_m": radius, "stale_cache": got.stale},
    )


async def cell_coverage(d: Deps, args: dict[str, Any]) -> Envelope:
    key = d.keys.get("opencellid")
    if not key:
        raise ToolFailure("source_unavailable", "OpenCellID: нет ключа OPENCELLID_API_KEY")
    u, radius = await d.store.unit(args["unit_id"]), number(args, "radius_m", 500)
    e = radius / 111_320.0
    params = {"key": key, "BBOX": f"{u.lat - e},{u.lon - e},{u.lat + e},{u.lon + e}", "format": "json", "limit": 200}
    got = await d.sources.get_json("opencellid", OPENCELLID, params, ttl_s=30 * 86400.0)
    try:
        counts = pk.parse_cells(got.data)
    except ValueError as exc:
        raise ToolFailure("source_unavailable", str(exc)) from exc
    return envelope(
        counts, "opencellid", got.version, "official_dataset", {"radius_m": radius, "stale_cache": got.stale}
    )


TOOLS: dict[str, Handler] = {
    "city.construction_near": construction_near,
    "city.events_near": events_near,
    "city.tourism_intensity": tourism_intensity,
    "city.wifi_hotspots": wifi_hotspots,
    "city.bike_share": bike_share,
    "city.cell_coverage": cell_coverage,
    "city.ev_chargers": ev_chargers,
}
