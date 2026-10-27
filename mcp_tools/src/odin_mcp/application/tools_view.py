"""view-mcp: видимость по лучам на DSM, закат/рассвет, открытость неба."""

import asyncio
from collections.abc import Callable
from typing import Any

from odin_mcp.application.common import envelope, number
from odin_mcp.application.ports import Deps, Handler
from odin_mcp.application.view_blockers import blockers_evidence
from odin_mcp.application.view_landmark import resolve
from odin_mcp.domain import analysis
from odin_mcp.domain.landmarks import Landmark
from odin_mcp.domain.model import Envelope, Facade, ToolFailure, UnitContext
from odin_mcp.domain.sun import sun_azimuths
from odin_mcp.domain.viewshed import Surface


async def _surface(d: Deps, u: UnitContext) -> Surface:
    s = await asyncio.to_thread(d.rasters.surface_at, u.x, u.y)
    if not s.contains(u.x, u.y):
        raise ToolFailure("out_of_region", "точка вне покрытия растра высот")
    return s


def _first(shares: list[float], floors: tuple[int, ...], min_share: float) -> int | None:
    return next((fl for fl, sh in zip(floors, shares, strict=True) if sh >= min_share), None)


def _shares_fn(
    u: UnitContext, s: Surface, args: dict[str, Any], lm: Landmark | None
) -> Callable[[Facade], list[float]]:
    target = args["target"]
    if target == "sea":
        max_m = number(args, "max_distance_m", analysis.SEA_MAX_M)
        return lambda f: analysis.sea_shares(s, f, u.floors, max_m)
    if lm is not None:
        return lambda f: analysis.landmark_shares(s, f, u.floors, lm, u.lat, u.lon, u.x, u.y)
    sector = args.get("sector")
    if not sector:
        raise ToolFailure("invalid_input", "target=azimuth_sector требует sector [от, до]")
    return lambda f: analysis.sector_shares(s, f, u.floors, float(sector[0]), float(sector[1]))


def _best(rows: list[tuple[Facade, list[float], int | None]]) -> tuple[Facade, list[float], int | None]:
    """Лучший фасад: максимальная доля с верхнего этажа, при равенстве — тот, где видно с более низкого этажа."""
    return max(rows, key=lambda r: (max(r[1], default=0.0), -(r[2] if r[2] is not None else 10**6)))


async def visibility(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    min_share = number(args, "min_share", 0.05)
    s = await _surface(d, u)
    landmark = await resolve(d, u, s, args.get("landmark")) if args["target"] == "landmark" else None
    fn = _shares_fn(u, s, args, landmark.landmark if landmark else None)
    rows: list[tuple[Facade, list[float], int | None]] = []
    for f in u.facades:
        sh = await asyncio.to_thread(fn, f)
        rows.append((f, sh, _first(sh, u.floors, min_share)))
    facade, shares, from_floor = _best(rows)
    max_m = number(args, "max_distance_m", analysis.SEA_MAX_M)
    result = {
        "visible": from_floor is not None,
        "share": round(max(shares, default=0.0), 3),
        "from_floor": from_floor,
        "by_floor": [{"floor": fl, "share": round(sh, 3)} for fl, sh in zip(u.floors, shares, strict=True)],
        "facade_side": facade.side,
    }
    evidence = {
        "target": args["target"],
        "sector_deg": analysis.HALF_VIEW_DEG,
        "max_ray_m": analysis.MAX_RAY_M,
        "min_share": min_share,
        "max_distance_m": max_m if args["target"] == "sea" else None,
        "facade_azimuth": facade.azimuth,
        "facades_checked": len(u.facades),
        "blockers": await blockers_evidence(
            s, u, facade, from_floor, args, landmark.landmark if landmark else None, max_m
        ),
        "synthetic_facades": u.synthetic_facades,
        "floors_assumed": u.extra.get("floors_assumed", False),
        **(landmark.evidence if landmark else {}),
    }
    return envelope(result, "dsm_raster", d.rasters.version(), "geo_compute", evidence)


def _sun_for(s: Surface, f: Facade, floors: tuple[int, ...], az: dict[int, float]) -> list[analysis.SunRow]:
    return analysis.sun_rows(s, f, floors, az)


async def sun_events(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    months = sorted({int(m) for m in args.get("months") or range(1, 13)})
    az = sun_azimuths(u.lat, u.lon, args["event"], months)
    s = await _surface(d, u)
    per_facade = [(f, await asyncio.to_thread(_sun_for, s, f, u.floors, az)) for f in u.facades]
    facade, rows = max(per_facade, key=lambda r: sum(x.from_floor is not None for x in r[1]))
    visible_rows = [r for r in rows if r.from_floor is not None]
    result = {
        "visible": bool(visible_rows),
        "months_visible": [r.month for r in visible_rows],
        # ponytail: from_floor — самый низкий этаж, с которого событие видно хотя бы в один месяц
        "from_floor": min((r.from_floor for r in visible_rows if r.from_floor is not None), default=None),
        "over_sea": any(r.over_sea for r in visible_rows),
        "by_month": [{"month": r.month, "azimuth_deg": r.azimuth_deg, "from_floor": r.from_floor} for r in rows],
        "facade_side": facade.side,
    }
    evidence = {
        "event": args["event"],
        "reference": "astral, 15-е число месяца",
        "facade_azimuth": facade.azimuth,
        "open_horizon_deg": analysis.OPEN_HORIZON_DEG,
        # азимут события по месяцам, где оно видно: карта доказательств рисует по ним лучи
        "azimuths": {str(r.month): r.azimuth_deg for r in visible_rows},
        "synthetic_facades": u.synthetic_facades,
    }
    return envelope(result, "astral+dsm_raster", d.rasters.version(), "geo_compute", evidence)


async def sky_openness(d: Deps, args: dict[str, Any]) -> Envelope:
    """Открытость неба и «каньон» улицы. Hotel-юнит — самый светлый фасад (макс. SVF)."""
    u = await d.store.unit(args["unit_id"])
    s = await _surface(d, u)
    floor, own = int(args.get("floor", 1)), await d.store.footprint(u)
    rows = [(f, *await asyncio.to_thread(analysis.openness, s, f, floor, own)) for f in u.facades]
    facade, svf, ratio = max(rows, key=lambda r: (r[1], -r[2]))
    evidence = {
        "floor": floor,
        "facade_azimuth": facade.azimuth,
        "ray_m": analysis.SKY_RAY_M,
        "own_building_excluded": bool(own),
        "facades_checked": len(u.facades),
        "synthetic_facades": u.synthetic_facades,
    }
    result = {"sky_view_factor": svf, "canyon_ratio": ratio, "facade_side": facade.side}
    return envelope(result, "dsm_raster", d.rasters.version(), "geo_compute", evidence)


TOOLS: dict[str, Handler] = {
    "view.visibility": visibility,
    "view.sun_events": sun_events,
    "view.sky_openness": sky_openness,
}
