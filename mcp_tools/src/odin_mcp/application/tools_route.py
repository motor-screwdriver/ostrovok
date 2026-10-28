"""route-mcp: GraphHopper (пешком/авто/изохроны) и OTP (общественный транспорт)."""

import asyncio
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from odin_mcp.application.common import envelope, number
from odin_mcp.application.ports import Deps, Handler
from odin_mcp.domain.geometry import local_area_km2, simplify_polygon
from odin_mcp.domain.model import Envelope, Feature, ToolFailure, UnitContext

TZ = ZoneInfo("Europe/Madrid")
MAJOR = ("primary", "trunk", "motorway")
CANDIDATES = 4  # сколько ближайших по прямой целей маршрутизируем в to_nearest
ROUTE_TTL_S = 7 * 86400.0  # граф статичен
NEAREST_RADIUS_M = 5000.0


def _gh(d: Deps) -> str:
    return d.urls.get("graphhopper", "http://localhost:8989").rstrip("/")


async def _route(d: Deps, a: tuple[float, float], b: tuple[float, float]) -> dict[str, Any]:
    params = {
        "point": [f"{a[0]},{a[1]}", f"{b[0]},{b[1]}"],
        "profile": "foot",
        "elevation": "true",
        "points_encoded": "false",
        "details": "road_class",
        "instructions": "false",
    }
    got = await d.sources.get_json("graphhopper", f"{_gh(d)}/route", params, ttl_s=ROUTE_TTL_S)
    paths = got.data.get("paths") if isinstance(got.data, dict) else None
    if not paths:
        raise ToolFailure("not_found", "GraphHopper не нашёл пешеходный маршрут")
    return {**paths[0], "_stale": got.stale, "_version": got.version}


async def _nearest_route(d: Deps, u: UnitContext, flt: dict[str, Any]) -> tuple[dict[str, Any], Feature | None, int]:
    cands = await d.store.features(flt, u.x, u.y, NEAREST_RADIUS_M, CANDIDATES)
    if not cands:
        # Цели нет в радиусе — это не отказ источника, а «дальше N м»: отдаём пустой маршрут,
        # признак решает через if_none (как found=false у geo.nearest), а не ретраится вхолостую.
        return {"time": None, "beyond": NEAREST_RADIUS_M}, None, 0
    results = await asyncio.gather(*(_route(d, (u.lat, u.lon), (c.lat, c.lon)) for c in cands), return_exceptions=True)
    ok = [(r, c) for r, c in zip(results, cands, strict=True) if isinstance(r, dict)]
    if not ok:
        errors = [r for r in results if isinstance(r, ToolFailure)]
        raise errors[0] if errors else ToolFailure("not_found", "маршрут ни до одной цели не найден")
    best, cand = min(ok, key=lambda rc: rc[0]["time"])
    return best, cand, len(cands)


async def walk_route(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    if ("to" in args) == ("to_nearest" in args):
        raise ToolFailure("invalid_input", "нужен ровно один из параметров: to, to_nearest")
    name, tried = None, 1
    if "to" in args:
        path = await _route(d, (u.lat, u.lon), (args["to"]["lat"], args["to"]["lon"]))
    else:
        path, cand, tried = await _nearest_route(d, u, dict(args["to_nearest"]))
        name = cand.name if cand else None
    coords = [(c[0], c[1]) for c in path.get("points", {}).get("coordinates", [])]
    classes = {c for _, _, c in path.get("details", {}).get("road_class", []) if c.replace("_link", "") in MAJOR}
    crossed = set(await d.store.major_roads_crossed(coords)) if coords else set()
    roads = sorted({c.replace("_link", "") for c in classes} | crossed)
    beyond = path.get("beyond")
    result = {
        "minutes": None if beyond else round(path["time"] / 60000.0, 1),
        "distance_m": beyond if beyond else round(path["distance"], 1),
        "beyond_radius_m": beyond,
        "ascend_m": 0.0 if beyond else round(path.get("ascend", 0.0), 1),
        "descend_m": 0.0 if beyond else round(path.get("descend", 0.0), 1),
        "crosses_major_road": False if beyond else bool(roads),
        "major_roads": [] if beyond else roads,
        "target_name": name,
    }
    evidence = {
        "params": {"unit_id": u.unit_id, "origin": {"lat": u.lat, "lon": u.lon}, **args},
        "route_geometry": path.get("points"),
        "url": _route_url(d, u, coords),
        "profile": "foot",
        "candidates_routed": tried,
        "stale_cache": path.get("_stale", False),
        "graphhopper": path.get("_version"),
    }
    return envelope(result, "graphhopper", await d.store.source_version("osm", "graphhopper"), "geo_compute", evidence)


def _route_url(d: Deps, unit: UnitContext, coords: list[tuple[float, float]]) -> str:
    if not coords:
        return _gh(d)
    lon, lat = coords[-1]
    params = [("point", f"{unit.lat},{unit.lon}"), ("point", f"{lat},{lon}"), ("profile", "foot")]
    return f"{_gh(d)}/route?{urlencode(params)}"


async def isochrone(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    minutes, profile = number(args, "minutes", 10), args.get("profile", "foot")
    params = {"point": f"{u.lat},{u.lon}", "profile": profile, "time_limit": int(minutes * 60), "buckets": 1}
    got = await d.sources.get_json("graphhopper", f"{_gh(d)}/isochrone", params, ttl_s=ROUTE_TTL_S)
    polys = got.data.get("polygons") if isinstance(got.data, dict) else None
    if not polys:
        raise ToolFailure("not_found", "GraphHopper вернул пустую изохрону")
    geometry = polys[0]["geometry"]
    simple = simplify_polygon(geometry)  # упрощённый полигон для карты доказательств
    area = local_area_km2([(p[0], p[1]) for p in geometry["coordinates"][0]])
    return envelope(
        {"area_km2": round(area, 3), "geojson": geometry},
        "graphhopper",
        got.version,
        "geo_compute",
        {"profile": profile, "minutes": minutes, "stale_cache": got.stale, "isochrone_geometry": simple},
    )


def _otp_when(depart_at: str | None, now: datetime) -> tuple[str, str, bool]:
    """(дата, время, ночной ли запрос). 'night' — ближайшие 02:00."""
    if depart_at in (None, ""):
        return now.date().isoformat(), now.strftime("%H:%M"), False
    if depart_at == "night":
        t = now.replace(hour=2, minute=0, second=0, microsecond=0)
        t = t if t > now else t + timedelta(days=1)
        return t.date().isoformat(), "02:00", True
    try:
        t = datetime.fromisoformat(str(depart_at))
    except ValueError as exc:
        raise ToolFailure("invalid_input", 'depart_at: ISO-время или "night"') from exc
    return t.date().isoformat(), t.strftime("%H:%M"), False


OTP_QUERY = """query($from: InputCoordinates!, $to: InputCoordinates!, $date: String!, $time: String!) {
 plan(from: $from, to: $to, date: $date, time: $time, transportModes: [{mode: TRANSIT}, {mode: WALK}]) {
  itineraries { duration legs { mode duration route { shortName } from { name } to { name } } } } }"""


async def transit_trip(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    url = d.urls.get("otp")
    if not url:
        raise ToolFailure("source_unavailable", "OTP не настроен (OTP_URL)")
    date, time_, night = _otp_when(args.get("depart_at"), d.now().astimezone(TZ))
    src = args["from"]
    body = {
        "query": OTP_QUERY,
        "variables": {
            "from": {"lat": src["lat"], "lon": src["lon"]},
            "to": {"lat": u.lat, "lon": u.lon},
            "date": date,
            "time": time_,
        },
    }
    got = await d.sources.post_json("otp", f"{url.rstrip('/')}/otp/gtfs/v1", body, ttl_s=86400.0, idempotent=True)
    plan = ((got.data or {}).get("data") or {}).get("plan") if isinstance(got.data, dict) else None
    its = (plan or {}).get("itineraries") or []
    if not its:
        raise ToolFailure("not_found", "OTP не нашёл маршрут")
    best = min(its, key=lambda i: i["duration"])
    transit = [leg for leg in best["legs"] if leg["mode"] not in ("WALK", "BICYCLE")]
    legs = [
        {
            "mode": x["mode"],
            "minutes": round(x["duration"] / 60, 1),
            "route": (x.get("route") or {}).get("shortName"),
            "from": (x.get("from") or {}).get("name"),
            "to": (x.get("to") or {}).get("name"),
        }
        for x in best["legs"]
    ]
    result = {
        "minutes": round(best["duration"] / 60, 1),
        "transfers": max(0, len(transit) - 1),
        "night_service": night and bool(transit),
        "legs": legs,
    }
    return envelope(result, "otp", got.version, "geo_compute", {"date": date, "time": time_, "stale_cache": got.stale})


TOOLS: dict[str, Handler] = {
    "route.walk_route": walk_route,
    "route.isochrone": isochrone,
    "route.transit_trip": transit_trip,
}
