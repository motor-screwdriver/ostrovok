"""route-mcp: GraphHopper и OTP на записанных ответах."""

import math

import httpx
import pytest
from rasterio.warp import transform

from odin_mcp.domain.model import ToolFailure
from tests.support import world_http
from tests.support.helpers import always, run, with_http
from tests.support.world_db import FAR_UNIT, UNIT_HOTEL, X0, Y0


def _latlon(dx: float, dy: float) -> dict[str, float]:
    lon, lat = transform("EPSG:25831", "EPSG:4326", [X0 + dx], [Y0 + dy])
    return {"lat": lat[0], "lon": lon[0]}


def _gh(road_class: str = "footway", slow_north: bool = False):
    def handler(request: httpx.Request) -> httpx.Response:
        a, b = (tuple(float(v) for v in p.split(",")) for p in request.url.params.get_list("point"))
        north = b[0] > _latlon(0, 45)["lat"]  # цель севернее «бара 1»
        time_ms = (100_000 if north else 900_000) if slow_north is False else (900_000 if north else 100_000)
        path = {
            "distance": 300.0,
            "time": time_ms,
            "ascend": 2.0,
            "descend": 1.0,
            "points": {"coordinates": [[a[1], a[0], 1], [b[1], b[0], 1]]},
            "details": {"road_class": [[0, 1, road_class]]},
        }
        return httpx.Response(200, json={"paths": [path]}, headers={"Date": "Fri, 23 Oct 2026 10:00:00 GMT"})

    return handler


async def test_walk_route_to_nearest_picks_minimum_time_not_nearest_straight_line(server):
    deps = with_http(server.deps, _gh())
    flt = {"layer": "osm", "tags": {"amenity": ["bar", "pub"]}}

    r = await run(deps, "route.walk_route", unit_id=UNIT_HOTEL, to_nearest=flt)

    assert r["result"]["target_name"] == "Bar 2" and r["result"]["minutes"] == pytest.approx(
        1.7, abs=0.05
    )  # «Bar 1» ближе по прямой, но дольше идти
    assert r["evidence"]["candidates_routed"] == 2


async def test_walk_route_crossing_primary_road_geometrically(server):
    deps = with_http(server.deps, _gh())  # прямая от отеля на запад через линию primary x=430900

    r = (await run(deps, "route.walk_route", unit_id=UNIT_HOTEL, to=_latlon(-150, 0)))["result"]

    assert r["crosses_major_road"] is True and r["major_roads"] == ["primary"]


async def test_walk_route_not_crossing_when_residential_only(server):
    deps = with_http(server.deps, _gh())

    r = (await run(deps, "route.walk_route", unit_id=UNIT_HOTEL, to=_latlon(-50, 0)))["result"]  # не доходя до primary

    assert r["crosses_major_road"] is False and r["major_roads"] == []


async def test_walk_route_walking_along_primary_counts_as_major(server):
    deps = with_http(server.deps, _gh(road_class="primary_link"))

    r = (await run(deps, "route.walk_route", unit_id=UNIT_HOTEL, to=_latlon(100, 0)))["result"]

    assert r["crosses_major_road"] is True and r["major_roads"] == ["primary"]


@pytest.mark.parametrize("args", [{}, {"to": {"lat": 1, "lon": 1}, "to_nearest": {"layer": "osm"}}])
async def test_walk_route_needs_exactly_one_target(server, args):
    with pytest.raises(ToolFailure) as err:
        await run(with_http(server.deps, _gh()), "route.walk_route", unit_id=UNIT_HOTEL, **args)

    assert err.value.code == "invalid_input"


async def test_walk_route_no_candidates_is_beyond_radius_not_error(server):
    """Цели нет в радиусе 5 км — это «дальше», а не отказ: признак решает через if_none."""
    env = await run(with_http(server.deps, _gh()), "route.walk_route", unit_id=FAR_UNIT,
                    to_nearest={"layer": "osm", "kind": "beach"})  # fmt: skip

    r = env["result"]
    assert (r["minutes"], r["target_name"]) == (None, None)
    assert r["beyond_radius_m"] == 5000 and r["distance_m"] == 5000
    assert r["crosses_major_road"] is False and r["major_roads"] == []


async def test_walk_route_graphhopper_down_is_source_unavailable_without_made_up_values(server):
    deps = with_http(server.deps, always(httpx.ConnectError("refused")))

    with pytest.raises(ToolFailure) as err:
        await run(deps, "route.walk_route", unit_id=UNIT_HOTEL, to_nearest={"layer": "osm", "kind": "beach"})

    assert err.value.code == "source_unavailable"


async def test_isochrone_area_from_polygon(server):
    r = (await run(server.deps, "route.isochrone", unit_id=UNIT_HOTEL, minutes=10))["result"]

    assert r["area_km2"] == pytest.approx(
        0.01 * 111.32 * 0.01 * 111.32 * math.cos(math.radians(41.385)), rel=0.01
    )  # квадрат 0.01°×0.01° and r["geojson"]["type"] == "Polygon"


async def test_isochrone_evidence_carries_simplified_geometry(server):
    ev = (await run(server.deps, "route.isochrone", unit_id=UNIT_HOTEL, minutes=15))["evidence"]

    geo = ev["isochrone_geometry"]
    assert geo["type"] == "Polygon" and len(geo["coordinates"][0]) == 5
    assert geo["coordinates"][0][0] == geo["coordinates"][0][-1]


async def test_transit_trip_night_service_and_transfers(server):
    r = (
        await run(
            server.deps,
            "route.transit_trip",
            unit_id=UNIT_HOTEL,
            **{"from": {"lat": 41.4, "lon": 2.17}},
            depart_at="night",
        )
    )["result"]

    assert (r["minutes"], r["transfers"], r["night_service"]) == (12.0, 0, True) and r["legs"][0]["route"] == "N7"


async def test_transit_trip_without_otp_url_is_source_unavailable(server):
    deps = with_http(server.deps, world_http.handler)
    deps.urls = {"graphhopper": "http://gh.test"}

    with pytest.raises(ToolFailure) as err:
        await run(deps, "route.transit_trip", unit_id=UNIT_HOTEL, **{"from": {"lat": 41.4, "lon": 2.17}})

    assert err.value.code == "source_unavailable"


async def test_transit_trip_bad_depart_at_is_invalid_input(server):
    with pytest.raises(ToolFailure) as err:
        await run(
            server.deps,
            "route.transit_trip",
            unit_id=UNIT_HOTEL,
            **{"from": {"lat": 41.4, "lon": 2.17}},
            depart_at="завтра",
        )

    assert err.value.code == "invalid_input"
