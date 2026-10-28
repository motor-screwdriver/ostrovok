"""city.ev_chargers: ближайшая зарядка для электромобиля — OSM (amenity=charging_station) и Open Charge Map.

Два источника сливаются здесь, а не наблюдениями агента: «расстояние до ближайшей» у каждого своё, и две
записи с разницей больше допуска дали бы ложный конфликт. Берём ближайшую из обоих; evidence показывает, что нашёл
каждый и подтверждает ли OCM ту же точку OSM (в CONFIRM_M). Нет ключа OPENCHARGEMAP_API_KEY или OCM недоступен —
ответ только по OSM, source=osm, причина в evidence.
"""

from typing import Any

from odin_mcp.application.common import envelope, number
from odin_mcp.application.ports import Deps
from odin_mcp.domain.model import Envelope, ToolFailure, UnitContext
from odin_mcp.domain.parse_charging import Charger, parse_chargers

OCM = "https://api.openchargemap.io/v3/poi/"
DAY = 86400.0
OSM_FILTER = {"layer": "osm", "tags": {"amenity": "charging_station"}}
CONFIRM_M = 50.0  # та же станция: точки OSM и OCM ближе 50 м


async def _ocm(d: Deps, u: UnitContext, radius: float) -> tuple[list[Charger] | None, str | None, str | None]:
    """(зарядки OCM | None, версия, почему без OCM)."""
    key = d.keys.get("openchargemap")
    if not key:
        return None, None, "нет ключа OPENCHARGEMAP_API_KEY"
    params = {"output": "json", "latitude": round(u.lat, 5), "longitude": round(u.lon, 5),
              "distance": round(radius / 1000, 3), "distanceunit": "KM", "maxresults": 100,
              "compact": "true", "verbose": "false", "key": key}  # fmt: skip
    try:
        got = await d.sources.get_json("openchargemap", OCM, params, ttl_s=30 * DAY)
        return parse_chargers(got.data, u.lat, u.lon, radius), got.version, None
    except (ToolFailure, ValueError) as exc:
        return None, None, f"Open Charge Map недоступен: {str(exc)[:120]}"


async def ev_chargers(d: Deps, args: dict[str, Any]) -> Envelope:
    u, radius = await d.store.unit(args["unit_id"]), number(args, "radius_m", 2000)
    osm = (await d.store.features(OSM_FILTER, u.x, u.y, radius, 1))[:1]
    osm_m = round(osm[0].distance_m, 1) if osm else None
    ocm, ocm_version, why = await _ocm(d, u, radius)
    best = [(osm_m, osm[0].name, "osm")] if osm_m is not None else []
    best += [(c.distance_m, c.name, "openchargemap") for c in (ocm or [])[:1]]
    nearest = min(best, default=(None, None, None), key=lambda b: b[0] or 0.0)
    confirmed = bool(ocm) and osm_m is not None and any(abs(c.distance_m - osm_m) <= CONFIRM_M for c in ocm or [])
    result = {"count": len(ocm) if ocm is not None else len(osm), "nearest_m": nearest[0], "name": nearest[1],
              "found_by": nearest[2]}  # fmt: skip
    evidence = {"radius_m": radius, "osm_nearest_m": osm_m, "ocm_nearest_m": ocm[0].distance_m if ocm else None,
                "ocm_count": len(ocm) if ocm is not None else None, "osm_confirmed_by_ocm": confirmed,
                "ocm_skipped": why}  # fmt: skip
    source = "osm+openchargemap" if ocm is not None else "osm"
    version = (
        f"{await d.store.source_version('osm')}+{ocm_version}" if ocm_version else await d.store.source_version("osm")
    )
    return envelope(result, source, version, "geo_compute", evidence)
