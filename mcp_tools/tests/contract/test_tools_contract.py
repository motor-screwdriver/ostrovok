"""Контракт contracts/mcp-tools.yaml через НАСТОЯЩИЙ MCP-клиент (streamable HTTP) к приложению в процессе."""

from contextlib import asynccontextmanager
from typing import Any

import httpx
import jsonschema
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from odin_mcp.interface.contract import load_contract
from tests.support.world_db import FAR_UNIT, NOWHERE, UNIT_E, UNIT_HOTEL, UNIT_W

CONTRACT = load_contract()
ALL_TOOLS = [(s, t) for s, spec in CONTRACT["servers"].items() for t in spec["tools"]]
BEACH = {"layer": "osm", "kind": "beach"}
SAMPLES: dict[str, dict[str, Any]] = {
    "geo.nearest": {"unit_id": UNIT_HOTEL, "filter": BEACH, "radius_m": 1000},
    "geo.count_within": {"unit_id": UNIT_HOTEL, "filter": {"layer": "osm", "kind": "poi"}, "radius_m": 500},
    "geo.density": {"unit_id": UNIT_HOTEL, "filter": {"layer": "osm", "kind": "poi"}, "radius_m": 500},
    "geo.distance_to_point": {"unit_id": UNIT_HOTEL, "point": {"lat": 41.40, "lon": 2.17}},
    "geo.in_zone": {"unit_id": UNIT_HOTEL, "filter": {"layer": "district"}},
    "geo.road_access": {"unit_id": UNIT_HOTEL},
    "geo.nearest_open": {"unit_id": UNIT_HOTEL, "filter": {"layer": "osm", "tags": {"amenity": "pharmacy"}}},
    "route.walk_route": {"unit_id": UNIT_HOTEL, "to_nearest": BEACH},
    "route.isochrone": {"unit_id": UNIT_HOTEL, "minutes": 10},
    "route.transit_trip": {"unit_id": UNIT_HOTEL, "from": {"lat": 41.40, "lon": 2.17}, "depart_at": "night"},
    "view.visibility": {"unit_id": UNIT_HOTEL, "target": "sea"},
    "view.sun_events": {"unit_id": UNIT_HOTEL, "event": "sunset"},
    "view.sky_openness": {"unit_id": UNIT_E},
    "noise.facade_noise": {"unit_id": UNIT_E},
    "noise.noise_proxy": {"unit_id": UNIT_E},
    "env.climate_monthly": {"unit_id": UNIT_HOTEL},
    "env.sea_temp_monthly": {"unit_id": UNIT_HOTEL},
    "env.air_quality": {"unit_id": UNIT_HOTEL, "source": "xvpca"},
    "env.bathing_water": {"unit_id": UNIT_HOTEL},
    "city.construction_near": {"unit_id": UNIT_HOTEL, "radius_m": 200},
    "city.events_near": {"unit_id": UNIT_HOTEL},
    "city.tourism_intensity": {"unit_id": UNIT_HOTEL},
    "city.wifi_hotspots": {"unit_id": UNIT_HOTEL},
    "city.bike_share": {"unit_id": UNIT_HOTEL, "radius_m": 5000},
    "city.cell_coverage": {"unit_id": UNIT_HOTEL},
    "city.ev_chargers": {"unit_id": UNIT_HOTEL},
    "knowledge.building_facts": {"unit_id": UNIT_HOTEL},
    "knowledge.hotel_tags": {"unit_id": UNIT_HOTEL, "keys": ["stars", "dog"]},
    "knowledge.registry_record": {"unit_id": UNIT_HOTEL},
    "knowledge.wikidata_near": {"unit_id": UNIT_HOTEL},
    "knowledge.commons_photos": {"unit_id": UNIT_HOTEL},
    "knowledge.street_images": {"unit_id": UNIT_HOTEL},
    "text.fetch_hotel_text": {"unit_id": UNIT_HOTEL},
    "text.extract": {
        "unit_id": UNIT_HOTEL,
        "feature_codes": ["pets_allowed"],
        "text": "Pets are welcome in our hotel.",
    },
}


@asynccontextmanager
async def session(base: str, server: str):
    async with streamablehttp_client(f"{base}/{server}/mcp") as (r, w, _), ClientSession(r, w) as s:
        await s.initialize()
        yield s


async def call(server, srv: str, tool: str, args: dict[str, Any]):
    async with session(server.base, srv) as s:
        return await s.call_tool(tool, args)


def test_samples_cover_every_contract_tool():
    assert {f"{s}.{t}" for s, t in ALL_TOOLS} == set(SAMPLES)


@pytest.mark.parametrize(("srv", "tool"), ALL_TOOLS)
async def test_tool_returns_valid_envelope_and_output(server, srv, tool):
    res = await call(server, srv, tool, SAMPLES[f"{srv}.{tool}"])

    assert not res.isError, res.structuredContent
    body = res.structuredContent
    jsonschema.validate(body, CONTRACT["envelope"])
    jsonschema.validate(body["result"], CONTRACT["servers"][srv]["tools"][tool]["output"])
    assert (
        body["method"] == CONTRACT["servers"][srv]["tools"][tool]["method"]
        or body["method"] in CONTRACT["envelope"]["properties"]["method"]["enum"]
    )
    assert body["source"] and body["source_version"]


@pytest.mark.parametrize("srv", list(CONTRACT["servers"]))
async def test_list_tools_matches_contract(server, srv):
    async with session(server.base, srv) as s:
        tools = {t.name: t for t in (await s.list_tools()).tools}

    expected = CONTRACT["servers"][srv]["tools"]
    assert set(tools) == set(expected)
    for name, spec in expected.items():
        assert tools[name].inputSchema["required"] == spec["input"].get("required", [])


@pytest.mark.parametrize(
    ("srv", "tool", "args", "code"),
    [
        ("geo", "nearest", {"unit_id": NOWHERE, "filter": BEACH}, "not_found"),
        ("geo", "nearest", {"unit_id": "не-uuid", "filter": BEACH}, "invalid_input"),
        ("geo", "nearest", {"unit_id": UNIT_HOTEL}, "invalid_input"),  # нет filter
        ("geo", "nearest", {"unit_id": UNIT_HOTEL, "filter": {"layer": "wms"}}, "invalid_input"),
        ("geo", "nearest", {"unit_id": UNIT_HOTEL, "filter": BEACH, "radius_m": 99999}, "invalid_input"),
        ("geo", "count_within", {"unit_id": UNIT_HOTEL, "filter": BEACH, "radius_m": "много"}, "invalid_input"),
        ("view", "visibility", {"unit_id": UNIT_HOTEL, "target": "moon"}, "invalid_input"),
        ("view", "visibility", {"unit_id": UNIT_HOTEL, "target": "landmark", "landmark": "eiffel"}, "invalid_input"),
        ("route", "walk_route", {"unit_id": UNIT_HOTEL}, "invalid_input"),
        ("noise", "facade_noise", {"unit_id": FAR_UNIT}, "not_found"),
        ("text", "extract", {"unit_id": UNIT_HOTEL, "feature_codes": ["нет_такого"], "text": "x"}, "invalid_input"),
    ],
)
async def test_tool_error_is_iserror_with_code(server, srv, tool, args, code):
    res = await call(server, srv, tool, args)

    assert res.isError
    assert res.structuredContent["error"]["code"] == code
    assert res.structuredContent["error"]["message"]


async def test_unknown_tool_is_invalid_input(server):
    res = await call(server, "geo", "teleport", {})

    assert res.isError and res.structuredContent["error"]["code"] == "invalid_input"


async def test_health_reports_servers_and_dependencies(server):
    async with httpx.AsyncClient() as c:
        r = await c.get(f"{server.base}/health")

    body = r.json()
    assert r.status_code == 200
    assert set(body["servers"]) == set(CONTRACT["servers"])
    assert body["dependencies"]["postgres"] == "ok"


async def test_metrics_exposes_tool_and_source_counters(server):
    await call(server, "env", "air_quality", SAMPLES["env.air_quality"])
    async with httpx.AsyncClient() as c:
        text = (await c.get(f"{server.base}/metrics")).text

    assert 'odin_tool_calls_total{status="ok",tool="env.air_quality"}' in text
    assert "odin_source_requests_total" in text
    assert "odin_circuit_state" in text


async def test_facade_units_differ_in_noise(server):
    east = (await call(server, "noise", "facade_noise", {"unit_id": UNIT_E})).structuredContent["result"]
    west = (await call(server, "noise", "facade_noise", {"unit_id": UNIT_W})).structuredContent["result"]

    assert (east["db"], east["quiet"]) == (57.7, False)
    assert (west["db"], west["quiet"]) == (47.0, True)
