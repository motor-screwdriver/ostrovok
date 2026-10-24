"""knowledge-mcp и city-mcp по таблицам БД (без внешних источников)."""

import pytest

from odin_mcp.domain.model import ToolFailure
from tests.support.helpers import run
from tests.support.world_db import FAR_UNIT, UNIT_HOTEL


async def test_hotel_tags_returns_only_requested_keys_and_reports_missing(server):
    r = await run(server.deps, "knowledge.hotel_tags", unit_id=UNIT_HOTEL, keys=["dog", "stars", "swimming_pool"])

    assert r["result"] == {"tags": {"dog": "yes", "stars": "4"}, "osm_id": "node/1"}
    assert r["evidence"]["keys_missing"] == ["swimming_pool"]
    assert r["method"] == "osm_tag" and r["source_version"] == "2026-10-01"


async def test_hotel_tags_hotel_without_osm_record_returns_empty_not_error(server):
    r = await run(server.deps, "knowledge.hotel_tags", unit_id=FAR_UNIT, keys=["dog"])

    assert r["result"] == {"tags": {}, "osm_id": None} and r["evidence"]["osm_record_found"] is False


async def test_hotel_tags_non_string_keys_is_invalid_input(server):
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "knowledge.hotel_tags", unit_id=UNIT_HOTEL, keys=[1])

    assert err.value.code == "invalid_input"


async def test_building_facts_from_catastro_and_missing_osm_building(server):
    r = await run(server.deps, "knowledge.building_facts", unit_id=UNIT_HOTEL)
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "knowledge.building_facts", unit_id=UNIT_HOTEL, source="osm")

    assert r["result"] == {"floors_above": 14, "year_built": 1900, "height_m": 44.8, "ref": "REF1"}
    assert r["source_version"] == "2026-08-21" and err.value.code == "not_found"


async def test_registry_record_found_and_not_found(server):
    found = (await run(server.deps, "knowledge.registry_record", unit_id=UNIT_HOTEL))["result"]
    missing = (await run(server.deps, "knowledge.registry_record", unit_id=FAR_UNIT))["result"]

    assert found == {
        "found": True,
        "stars": 4,
        "category": "Hotel 4 estrelles",
        "places": 250,
        "registry_id": "HB-000001",
    }
    assert missing["found"] is False and missing["stars"] is None


async def test_construction_near_counts_only_active_permits(server):
    r = await run(server.deps, "city.construction_near", unit_id=UNIT_HOTEL, radius_m=200)

    assert r["result"]["count"] == 1 and r["result"]["items"][0]["name"] == "Obra activa"  # «Obra vieja» истекла в 2012
    assert r["result"]["nearest_m"] == 70


async def test_events_near_default_window_and_explicit_dates(server):
    now = (await run(server.deps, "city.events_near", unit_id=UNIT_HOTEL))["result"]
    spring = (
        await run(server.deps, "city.events_near", unit_id=UNIT_HOTEL, date_from="2027-05-01", date_to="2027-05-03")
    )["result"]

    assert [i["name"] for i in now["items"]] == ["Festa"] and [i["name"] for i in spring["items"]] == ["Concert futur"]


async def test_events_near_bad_date_is_invalid_input(server):
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "city.events_near", unit_id=UNIT_HOTEL, date_from="вчера")

    assert err.value.code == "invalid_input"


async def test_tourism_intensity_from_hut_density(server):
    r = (await run(server.deps, "city.tourism_intensity", unit_id=UNIT_HOTEL))["result"]

    assert r["level"] == "low" and r["hut_per_km2"] == pytest.approx(6 / 0.7854, rel=0.01)


async def test_wifi_hotspots_count_and_nearest(server):
    r = (await run(server.deps, "city.wifi_hotspots", unit_id=UNIT_HOTEL))["result"]

    assert r["count"] == 2 and r["nearest_m"] == 110


async def test_city_layer_that_is_not_loaded_is_source_unavailable_not_zero(server):
    # слой playground в тестовой БД пуст: «0 площадок» было бы ложью — честно «источник недоступен»
    store = server.deps.store
    assert await store.dataset_size({"layer": "city:playground"}) == 0
    from odin_mcp.application.tools_city import _layer

    with pytest.raises(ToolFailure) as err:
        await _layer(server.deps, "playground", 0, 0, 100)

    assert err.value.code == "source_unavailable"
