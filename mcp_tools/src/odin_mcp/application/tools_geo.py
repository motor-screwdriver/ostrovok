"""geo-mcp: SQL по PostGIS-слоям."""

import math
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from odin_mcp.application.common import envelope, feature_point, number
from odin_mcp.application.ports import Deps, Handler
from odin_mcp.domain.geometry import bearing_deg
from odin_mcp.domain.hours import is_open_at
from odin_mcp.domain.model import Envelope, ToolFailure
from odin_mcp.domain.street import STREET_CLASSES, decide_access, to_street

TZ = ZoneInfo("Europe/Madrid")
SOURCES = {"osm": "osm", "overture": "overture_places", "city": "bcn_opendata"}
# Слои city_points не из Open Data BCN: своё имя источника, чтобы доверие (catalog/trust.yaml) и атрибуция были верны
CITY_SOURCES = {
    "ookla_mobile": "ookla", "ookla_fixed": "ookla", "beach_status": "generalitat_beaches",
    "cruise_month": "port_barcelona", "pollen_month": "open_meteo_cams",
}  # fmt: skip
CANDIDATES = 40  # сколько ближайших объектов проверяем в nearest_open


def _layer_source(flt: dict[str, Any]) -> str:
    layer = str(flt.get("layer", ""))
    if layer.startswith("city:") and layer[5:] in CITY_SOURCES:
        return CITY_SOURCES[layer[5:]]
    return SOURCES.get(layer.split(":", maxsplit=1)[0], layer)


async def _version(d: Deps, flt: dict[str, Any]) -> str:
    layer = str(flt.get("layer", ""))
    return await d.store.source_version(f"city_{layer[5:]}" if layer.startswith("city:") else _layer_source(flt))


def _flt(args: dict[str, Any]) -> dict[str, Any]:
    flt = args["filter"]
    layer = flt.get("layer", "")
    if layer not in ("osm", "overture") and not str(layer).startswith("city:"):
        raise ToolFailure("invalid_input", f"filter.layer: osm | overture | city:<dataset>, получено {layer!r}")
    return dict(flt)


async def nearest(d: Deps, args: dict[str, Any]) -> Envelope:
    u, flt, radius = await d.store.unit(args["unit_id"]), _flt(args), number(args, "radius_m", 2000)
    found = (await d.store.features(flt, u.x, u.y, radius, 1))[:1]
    res: dict[str, Any] = {"found": bool(found), "radius_m": radius, "distance_m": None, "name": None, "id": None}
    if found:
        f = found[0]
        res |= {
            "distance_m": round(f.distance_m, 1),
            "name": f.name,
            "id": f.id,
            "point": feature_point(f),
            "tags": f.tags,
        }
    return envelope(
        res, _layer_source(flt), await _version(d, flt), "geo_compute", {"filter": flt, "unit_xy": [u.x, u.y]}
    )


async def count_within(d: Deps, args: dict[str, Any]) -> Envelope:
    u, flt, radius = await d.store.unit(args["unit_id"]), _flt(args), number(args, "radius_m", 0)
    n = await d.store.count(flt, u.x, u.y, radius)
    return envelope(
        {"count": n, "radius_m": radius}, _layer_source(flt), await _version(d, flt), "geo_compute", {"filter": flt}
    )


async def density(d: Deps, args: dict[str, Any]) -> Envelope:
    u, flt, radius = await d.store.unit(args["unit_id"]), _flt(args), number(args, "radius_m", 0)
    n = await d.store.count(flt, u.x, u.y, radius)
    area_km2 = math.pi * radius**2 / 1e6
    return envelope(
        {"count": n, "per_km2": round(n / area_km2, 2)},
        _layer_source(flt),
        await _version(d, flt),
        "geo_compute",
        {"filter": flt, "radius_m": radius, "area_km2": round(area_km2, 4)},
    )


async def distance_to_point(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    p = args["point"]
    # ponytail: плоская аппроксимация на малых расстояниях (до ~20 км ошибка <0.1%); дальше — геодезическая формула.
    k = 111_320.0
    dx, dy = (p["lon"] - u.lon) * k * math.cos(math.radians(u.lat)), (p["lat"] - u.lat) * k
    res = {"distance_m": round(math.hypot(dx, dy), 1), "bearing_deg": round(bearing_deg(dx, dy), 1)}
    return envelope(res, "geometry", "n/a", "geo_compute", {"from": {"lat": u.lat, "lon": u.lon}, "to": p})


async def in_zone(d: Deps, args: dict[str, Any]) -> Envelope:
    u, flt = await d.store.unit(args["unit_id"]), dict(args["filter"])
    zone = await d.store.zone(flt, u.x, u.y)
    res = {"inside": zone is not None, "zone_name": zone[0] if zone else None, "zone_code": zone[1] if zone else None}
    if flt.get("layer") == "district":  # районы — свой источник; остальные слои — версия самого слоя (OSM и т.д.)
        source, version = "bcn_districts", await d.store.source_version("bcn_districts")
    else:
        source, version = _layer_source(flt), await _version(d, flt)
    return envelope(res, source, version, "geo_compute", {"filter": flt})


async def road_access(d: Deps, args: dict[str, Any]) -> Envelope:
    """Можно ли подъехать на машине ко входу: улица входа (по адресу отеля, иначе ближайшая) допускает авто."""
    u, radius = await d.store.unit(args["unit_id"]), number(args, "radius_m", 50)
    flt = {"layer": "osm", "kind": "road", "tags": {"highway": sorted(STREET_CLASSES)}}
    found = await d.store.features(flt, u.x, u.y, radius, 40)
    streets = [s for f in found if (s := to_street(f.name, f.tags, f.distance_m)) is not None]
    access = decide_access(streets, u.extra.get("address"))
    res: dict[str, Any] = {"car_access": None, "street": None, "road_class": None, "distance_m": None}
    evidence: dict[str, Any] = {"radius_m": radius, "address": u.extra.get("address"), "streets_checked": len(streets)}
    if access is None:
        evidence["reason"] = "улица входа не определена: адрес не сошёлся с названиями дорог, ближайшая далеко"
    else:
        street = access.street
        res |= {"car_access": access.car_access, "street": street.name, "road_class": street.highway}
        res["distance_m"] = round(street.distance_m, 1)
        evidence["matched_by"] = access.matched_by
    return envelope(res, "osm", await d.store.source_version("osm"), "geo_compute", evidence)


def _at(args: dict[str, Any], now: datetime) -> datetime:
    hh, _, mm = str(args.get("at", "02:00")).partition(":")
    if not (hh.isdigit() and mm.isdigit() and int(hh) < 24 and int(mm) < 60):
        raise ToolFailure("invalid_input", 'at: ожидается "HH:MM"')
    weekday = int(args.get("weekday", 5))
    base = now.astimezone(TZ).replace(hour=int(hh), minute=int(mm), second=0, microsecond=0)
    return base + timedelta(days=(weekday - base.weekday()) % 7)


async def nearest_open(d: Deps, args: dict[str, Any]) -> Envelope:
    u, flt, radius = await d.store.unit(args["unit_id"]), _flt(args), number(args, "radius_m", 1500)
    at = _at(args, d.now())
    unknown, hit = 0, None
    for f in await d.store.features(flt, u.x, u.y, radius, CANDIDATES):
        state = is_open_at(f.tags.get("opening_hours"), at)
        if state is None:
            unknown += 1
        elif state and hit is None:
            hit = f
    res: dict[str, Any] = {
        "found": hit is not None,
        "distance_m": None,
        "name": None,
        "opening_hours": None,
        "unknown_hours": unknown,
    }
    if hit:
        res |= {
            "distance_m": round(hit.distance_m, 1),
            "name": hit.name,
            "opening_hours": hit.tags.get("opening_hours"),
        }
    return envelope(
        res,
        _layer_source(flt),
        await _version(d, flt),
        "geo_compute",
        {"filter": flt, "at": at.isoformat(), "candidates_checked": CANDIDATES},
    )


TOOLS: dict[str, Handler] = {
    "geo.nearest": nearest,
    "geo.count_within": count_within,
    "geo.density": density,
    "geo.distance_to_point": distance_to_point,
    "geo.in_zone": in_zone,
    "geo.road_access": road_access,
    "geo.nearest_open": nearest_open,
}
