"""Заслоны вида для evidence view.visibility: какие здания закрывают линию взгляда с этажа ниже порога."""

import asyncio
import math
from typing import Any

from odin_mcp.domain import blockers as bl
from odin_mcp.domain.analysis import KM_PER_DEG
from odin_mcp.domain.landmarks import Landmark
from odin_mcp.domain.model import Facade, UnitContext
from odin_mcp.domain.viewshed import Surface


def _wgs(u: UnitContext, x: float, y: float) -> tuple[float, float]:
    """# ponytail: плоская аппроксимация от точки юнита (как у ориентиров); апгрейд — pyproj."""
    lat = u.lat + (y - u.y) / KM_PER_DEG
    return round(lat, 6), round(u.lon + (x - u.x) / (KM_PER_DEG * math.cos(math.radians(u.lat))), 6)


def _compute(
    s: Surface, u: UnitContext, f: Facade, floor: int, args: dict[str, Any], lm: Landmark | None, max_m: float
) -> list[bl.Blocker]:
    if args["target"] == "sea":
        return bl.sea_blockers(s, f, floor, max_m)
    if lm is not None:
        return bl.landmark_blockers(s, f, floor, lm, u.lat, u.lon, u.x, u.y)
    sector = args["sector"]
    return bl.sector_blockers(s, f, floor, float(sector[0]), float(sector[1]))


async def blockers_evidence(
    s: Surface,
    u: UnitContext,
    f: Facade,
    from_floor: int | None,
    args: dict[str, Any],
    lm: Landmark | None,
    max_m: float,
) -> list[dict[str, float]]:
    """Не больше 5 заслонов: azimuth_deg, distance_m от фасада, height_m — высота DSM над уровнем моря, lat/lon."""
    floor = bl.pick_floor(u.floors, from_floor)
    if floor is None:
        return []
    found = await asyncio.to_thread(_compute, s, u, f, floor, args, lm, max_m)
    out = []
    for b in found[: len(bl.FAN_DEG)]:
        lat, lon = _wgs(u, b.x, b.y)
        out.append(
            {
                "azimuth_deg": round(b.azimuth_deg, 1),
                "distance_m": round(b.distance_m, 1),
                "height_m": round(b.height_m, 1),
                "floor": floor,
                "lat": lat,
                "lon": lon,
            }
        )
    return out
