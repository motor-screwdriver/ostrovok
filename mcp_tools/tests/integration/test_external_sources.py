"""Адаптеры внешних источников на записанных ответах: нормальный, пустой, частичный, неожиданная схема, 5xx, таймаут."""

import httpx
import pytest

from odin_mcp.domain.model import ToolFailure
from tests.support import world_http
from tests.support.helpers import always, run, with_http
from tests.support.world_db import UNIT_HOTEL

ARGS = {"unit_id": UNIT_HOTEL}
TIMEOUT = httpx.ReadTimeout("t")


@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("env.air_quality", {"source": "open_meteo"}),
        ("env.air_quality", {"source": "xvpca"}),
        ("env.air_quality", {"source": "openaq"}),
        ("env.climate_monthly", {}),
        ("env.sea_temp_monthly", {}),
        ("env.bathing_water", {}),
        ("knowledge.wikidata_near", {}),
        ("knowledge.commons_photos", {}),
        ("knowledge.street_images", {}),
        ("city.bike_share", {}),
        ("city.cell_coverage", {}),
        ("route.walk_route", {"to": {"lat": 41.4, "lon": 2.18}}),
        ("route.isochrone", {"minutes": 10}),
        ("route.transit_trip", {"from": {"lat": 41.4, "lon": 2.17}}),
    ],
)
@pytest.mark.parametrize("failure", [httpx.Response(503), TIMEOUT, httpx.Response(200, text="<html>не json</html>")])
async def test_source_failure_is_source_unavailable_not_crash(server, tool, args, failure):
    deps = with_http(server.deps, always(failure))

    with pytest.raises(ToolFailure) as err:
        await run(deps, tool, **ARGS, **args)

    assert err.value.code == "source_unavailable"


@pytest.mark.parametrize(
    ("tool", "args", "payload", "code"),
    [
        ("env.air_quality", {"source": "open_meteo"}, {"current": {}}, "not_found"),  # пустые концентрации
        ("env.air_quality", {"source": "open_meteo"}, {"unexpected": 1}, "source_unavailable"),  # нет current
        ("env.air_quality", {"source": "xvpca"}, [], "not_found"),
        ("env.air_quality", {"source": "xvpca"}, {"error": "x"}, "not_found"),
        ("route.walk_route", {"to": {"lat": 41.4, "lon": 2.18}}, {"paths": []}, "not_found"),
        ("route.isochrone", {"minutes": 10}, {"polygons": []}, "not_found"),
        ("knowledge.wikidata_near", {}, {"nope": 1}, "source_unavailable"),
        ("city.cell_coverage", {}, {"error": "bad key"}, "source_unavailable"),
    ],
)
async def test_source_empty_or_unexpected_schema_maps_to_domain_error(server, tool, args, payload, code):
    deps = with_http(server.deps, always(httpx.Response(200, json=payload)))

    with pytest.raises(ToolFailure) as err:
        await run(deps, tool, **ARGS, **args)

    assert err.value.code == code


async def test_air_quality_partial_data_uses_available_pollutants(server):
    deps = with_http(
        server.deps, always(httpx.Response(200, json={"current": {"pm10": 55.0, "nitrogen_dioxide": None}}))
    )

    r = (await run(deps, "env.air_quality", **ARGS, source="open_meteo"))["result"]

    assert r["pm10"] == 55.0 and r["no2"] is None and r["category"] == "poor"  # pm10 50..100 → poor


async def test_air_quality_xvpca_picks_nearest_station_and_latest_hour(server):
    r = await run(server.deps, "env.air_quality", **ARGS, source="xvpca")

    assert r["result"]["station"] == "Barcelona (Test)" and r["result"]["no2"] == 35.0  # h02 — последний час
    assert r["result"]["pm10"] == 20.0 and r["source_version"] == "2026-10-23"


async def test_air_quality_openaq_without_key_is_source_unavailable(server):
    deps = with_http(server.deps, world_http.handler)
    deps.keys = {}

    with pytest.raises(ToolFailure) as err:
        await run(deps, "env.air_quality", **ARGS, source="openaq")

    assert "OPENAQ_API_KEY" in err.value.message and err.value.code == "source_unavailable"


@pytest.mark.parametrize(
    ("tool", "key"), [("city.cell_coverage", "opencellid"), ("knowledge.street_images", "mapillary")]
)
async def test_keyed_sources_without_key_are_source_unavailable(server, tool, key):
    deps = with_http(server.deps, world_http.handler)
    deps.keys = {}

    with pytest.raises(ToolFailure) as err:
        await run(deps, tool, **ARGS)

    assert err.value.code == "source_unavailable" and key.upper()[:4] in err.value.message.upper()


async def test_bathing_water_no_beaches_nearby_is_null_not_enum_value(server):
    deps = with_http(server.deps, always(httpx.Response(200, json={"features": []})))

    env = await run(deps, "env.bathing_water", **ARGS)

    assert env["result"] == {"quality": None, "beach": None, "season": None, "distance_m": None}
    assert "нет места купания" in env["evidence"]["reason"]


async def test_bathing_water_far_beach_is_null(server):
    far = {"bathingWaterName": "FAR", "latitude": 41.5, "longitude": 2.3, "qualityStatus": "Excellent"}
    deps = with_http(server.deps, always(httpx.Response(200, json={"features": [{"attributes": far}]})))

    assert (await run(deps, "env.bathing_water", **ARGS))["result"]["quality"] is None


async def test_bathing_water_reports_nearest_beach_and_latest_season(server):
    env = await run(server.deps, "env.bathing_water", **ARGS)

    assert (env["result"]["quality"], env["result"]["beach"], env["result"]["season"]) == (
        "excellent",
        "PLAYA TEST",
        2025,
    )
    assert env["evidence"]["season_age_years"] == 1 and env["evidence"]["outdated"] is False


async def test_bathing_water_falls_back_to_older_season_and_marks_outdated(server):
    def handler(request: httpx.Request) -> httpx.Response:
        if "_2025/" in str(request.url):
            return httpx.Response(200, json={"error": {"code": 404}})
        return world_http.handler(request)

    env = await run(with_http(server.deps, handler), "env.bathing_water", **ARGS)

    assert env["result"]["season"] == 2024 and env["evidence"]["outdated"] is True


async def test_area_features_share_one_request_per_grid_cell(server):
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return world_http.handler(request)

    deps = with_http(server.deps, handler)
    env = await run(deps, "env.climate_monthly", **ARGS)

    lat, lon = env["evidence"]["cell_center"]
    assert round((lat / 0.05) % 1, 3) == 0.5 and round((lon / 0.05) % 1, 3) == 0.5 and len(seen) == 1


async def test_sea_temp_warm_months_follow_threshold(server):
    hot = (await run(server.deps, "env.sea_temp_monthly", **ARGS, threshold_c=21))["result"]
    mild = (await run(server.deps, "env.sea_temp_monthly", **ARGS, threshold_c=16))["result"]

    assert hot["warm_months"] == [7, 8, 9, 10] and hot["warm_count"] == 4
    assert mild["warm_months"] == [5, 6, 7, 8, 9, 10, 11]
