"""noise-mcp: официальная карта шума по фасадам и эвристика по OSM."""

from typing import Any

from odin_mcp.application.common import envelope
from odin_mcp.application.ports import Deps, Handler
from odin_mcp.domain.geometry import angle_diff, bearing_deg
from odin_mcp.domain.model import Envelope, ToolFailure
from odin_mcp.domain.noise import is_quiet, proxy_db

FACADE_MAX_M = 30.0  # дальше этого фасадный отрезок карты шума — уже другой фасад


async def facade_noise(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    period, layer = args.get("period", "ln"), args.get("layer", "total")
    hit = await d.store.noise_facade(u.x, u.y, layer, period, FACADE_MAX_M)
    absent = False
    if hit is None:
        # Слой карты покрывает только фасады, на которые шумит источник этого типа (досуга — 15 из 26 тыс.
        # фасадов города, минимум замера 0,1 дБ). Фасад известен карте, но слоя на нём нет — это
        # «источник не моделируется», а не отказ источника; отдаём db=null, признак решает через if_none.
        known = await d.store.noise_facade(u.x, u.y, "total", "ln", FACADE_MAX_M)
        if known is None:
            raise ToolFailure("not_found", f"нет фасадного отрезка карты шума в {FACADE_MAX_M:.0f} м от юнита")
        hit, absent = (None, None, known[2]), True
    db, band, dist = hit
    result = {
        "db": db,
        "band": band,
        "quiet": None if db is None else is_quiet(db, period),
        "layer_absent": absent,
        "distance_m": round(dist, 1),
    }
    version = await d.store.source_version("bcn_noise_facades")
    return envelope(
        result,
        "bcn_noise_map",
        version,
        "official_dataset",
        {"layer": layer, "period": period, "max_distance_m": FACADE_MAX_M, "layer_absent": absent},
    )


def _road_behind(facade_azimuth: float | None, ux: float, uy: float, ctx: dict[str, Any]) -> bool:
    """Дорога «за зданием»: направление на её ближайшую точку отличается от нормали фасада больше чем на 90°."""
    if facade_azimuth is None or ctx.get("road_x") is None:
        return False
    return abs(angle_diff(bearing_deg(ctx["road_x"] - ux, ctx["road_y"] - uy), facade_azimuth)) > 90.0


async def noise_proxy(d: Deps, args: dict[str, Any]) -> Envelope:
    """Оценка по OSM. Hotel-юнит: «за зданием» считается отдельно для каждого фасада, берём самый тихий."""
    u = await d.store.unit(args["unit_id"])
    ctx = await d.store.road_context(u.x, u.y)
    azimuths = (
        [None] if u.synthetic_facades or not u.facades else [f.azimuth for f in u.facades]
    )  # выдуманные стороны — не данные
    cases = [(_road_behind(az, u.x, u.y, ctx), az) for az in azimuths]
    db, behind, az = min(
        (
            proxy_db(ctx.get("road_class"), ctx.get("road_m"), b, ctx.get("railway_m"), int(ctx.get("bars_100m", 0))),
            b,
            a,
        )
        for b, a in cases
    )
    quiet_facade = next((f for f in u.facades if f.azimuth == az), None)
    result = {
        "db_estimate": db,
        "quiet": is_quiet(db, "ln"),
        "nearest_major_road_m": None if ctx.get("road_m") is None else round(ctx["road_m"], 1),
        "railway_m": None if ctx.get("railway_m") is None else round(ctx["railway_m"], 1),
        "bars_100m": int(ctx.get("bars_100m", 0)),
        "facade_side": quiet_facade.side if quiet_facade else None,
    }
    evidence = {
        "road_class": ctx.get("road_class"),
        "road_behind_building": behind,
        "period": "ln",
        "model": "proxy_v1",
        "facades_checked": len(u.facades),
        "facade_pick": "самый тихий" if len(u.facades) > 1 else "единственный",
    }
    # своё имя источника: грубая оценка по OSM весит меньше тегов OSM (catalog/trust.yaml, osm_noise_proxy)
    return envelope(result, "osm_noise_proxy", await d.store.source_version("osm"), "geo_compute", evidence)


TOOLS: dict[str, Handler] = {"noise.facade_noise": facade_noise, "noise.noise_proxy": noise_proxy}
