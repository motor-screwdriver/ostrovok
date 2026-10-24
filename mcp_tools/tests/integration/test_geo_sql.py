"""geo-mcp на маленьком наборе в odin_test_mcp: ответы с известным результатом (расстояния посчитаны по плану)."""

import math

import pytest

from odin_mcp.domain.model import ToolFailure
from tests.support.helpers import run
from tests.support.world_db import FAR_UNIT, UNIT_E, UNIT_HOTEL

BEACH = {"layer": "osm", "kind": "beach"}
POI = {"layer": "osm", "kind": "poi"}


async def test_nearest_beach_returns_edge_distance_and_name(server):
    r = (await run(server.deps, "geo.nearest", unit_id=UNIT_HOTEL, filter=BEACH))["result"]

    assert r["found"] and r["name"] == "Platja Test"
    assert r["distance_m"] == pytest.approx(480.0, abs=0.5)  # до кромки полигона, а не до центра
    assert r["point"]["lat"] and r["point"]["lon"]


async def test_nearest_radius_smaller_than_distance_is_not_found(server):
    r = (await run(server.deps, "geo.nearest", unit_id=UNIT_HOTEL, filter=BEACH, radius_m=100))["result"]

    assert r == {"found": False, "radius_m": 100.0, "distance_m": None, "name": None, "id": None}


async def test_nearest_radius_zero_finds_nothing(server):
    r = (await run(server.deps, "geo.nearest", unit_id=UNIT_HOTEL, filter=POI, radius_m=0))["result"]

    assert r["found"] is False


async def test_nearest_ev_charging_by_tag(server):
    flt = {"layer": "osm", "tags": {"amenity": "charging_station"}}

    r = (await run(server.deps, "geo.nearest", unit_id=UNIT_HOTEL, filter=flt))["result"]

    assert r["distance_m"] == pytest.approx(math.hypot(60, 30), abs=0.5)
    assert r["tags"]["operator"] == "Endolla"


async def test_nearest_unit_outside_region_finds_nothing_without_error(server):
    r = (await run(server.deps, "geo.nearest", unit_id=FAR_UNIT, filter=BEACH, radius_m=20000))["result"]

    assert r["found"] is False


@pytest.mark.parametrize(
    ("tags", "expected"),
    [
        ({"amenity": ["bar", "pub"]}, 2),  # список значений
        ({"amenity": "*"}, 7),  # любой amenity: 2 бара + 4 аптеки + зарядка
        ({"amenity": "bar"}, 1),
        ({"amenity": "bar", "name": "Nope"}, 0),  # условия по И
        ({"nonexistent": "x"}, 0),
        ({"amenity'; DROP TABLE osm_features;--": "x"}, 0),  # ключ тоже параметр, не SQL
    ],
)
async def test_count_within_tag_filters(server, tags, expected):
    flt = {"layer": "osm", "tags": tags}

    r = (await run(server.deps, "geo.count_within", unit_id=UNIT_HOTEL, filter=flt, radius_m=400))["result"]

    assert r["count"] == expected


async def test_count_within_zero_radius_is_zero(server):
    assert (await run(server.deps, "geo.count_within", unit_id=UNIT_HOTEL, filter=POI, radius_m=0))["result"][
        "count"
    ] == 0


async def test_density_is_count_per_km2(server):
    r = await run(server.deps, "geo.density", unit_id=UNIT_HOTEL, filter={"layer": "city:wifi"}, radius_m=300)

    assert r["result"]["count"] == 2
    assert r["result"]["per_km2"] == pytest.approx(2 / (math.pi * 0.3**2), rel=0.01)
    assert r["evidence"]["area_km2"] == pytest.approx(math.pi * 0.09, abs=1e-3)


async def test_nearest_overture_by_category(server):
    r = (await run(server.deps, "geo.nearest", unit_id=UNIT_HOTEL, filter={"layer": "overture", "category": "cafe"}))[
        "result"
    ]

    assert r["name"] == "Cafe Uno"
    assert r["tags"]["website"] == "https://cafe.test"


async def test_nearest_city_layer_and_unknown_layer_dataset(server):
    wifi = (await run(server.deps, "geo.nearest", unit_id=UNIT_HOTEL, filter={"layer": "city:wifi"}))["result"]
    none = (await run(server.deps, "geo.nearest", unit_id=UNIT_HOTEL, filter={"layer": "city:nope"}))["result"]

    assert wifi["name"] == "WiFi 1" and none["found"] is False


async def test_in_zone_inside_and_outside_district(server):
    inside = (await run(server.deps, "geo.in_zone", unit_id=UNIT_HOTEL, filter={"layer": "district"}))["result"]
    outside = (await run(server.deps, "geo.in_zone", unit_id=FAR_UNIT, filter={"layer": "district"}))["result"]

    assert inside == {"inside": True, "zone_name": "El Test", "zone_code": "b:001"}
    assert outside["inside"] is False and outside["zone_name"] is None


async def test_distance_to_point_north_and_east(server):
    north = await run(
        server.deps, "geo.distance_to_point", unit_id=UNIT_HOTEL, point={"lat": server.lat + 0.01, "lon": server.lon}
    )
    east = await run(
        server.deps, "geo.distance_to_point", unit_id=UNIT_HOTEL, point={"lat": server.lat, "lon": server.lon + 0.01}
    )

    assert north["result"]["distance_m"] == pytest.approx(1113, abs=3)
    assert north["result"]["bearing_deg"] == pytest.approx(0, abs=0.1)
    assert east["result"]["bearing_deg"] == pytest.approx(90, abs=0.1)


@pytest.mark.parametrize(
    ("at", "weekday", "name", "dist", "unknown"),
    [
        (
            "02:00",
            5,
            "Farmacia 24h",
            300,
            2,
        ),  # ночь с пятницы на субботу: «Mo-Fr 9-14» закрыта; мусор и без тега — unknown
        ("10:00", 2, "Farmacia día", 100, 2),  # среда днём: открыта ближайшая
        ("15:00", 2, "Farmacia 24h", 300, 2),  # после 14:00 дневная закрылась
    ],
)
async def test_nearest_open_uses_opening_hours(server, at, weekday, name, dist, unknown):
    flt = {"layer": "osm", "tags": {"amenity": "pharmacy"}}

    r = (await run(server.deps, "geo.nearest_open", unit_id=UNIT_HOTEL, filter=flt, at=at, weekday=weekday))["result"]

    assert (r["name"], r["unknown_hours"]) == (name, unknown)
    assert r["distance_m"] == pytest.approx(dist, abs=1)


async def test_nearest_open_nothing_open_reports_not_found_but_counts_unknown(server):
    flt = {"layer": "osm", "tags": {"amenity": "pharmacy"}}

    r = (await run(server.deps, "geo.nearest_open", unit_id=UNIT_HOTEL, filter=flt, radius_m=160, at="02:00"))["result"]

    assert r["found"] is False and r["unknown_hours"] == 1  # «Farmacia ???» без разбираемых часов; 24h вне радиуса


async def test_nearest_open_bad_time_is_invalid_input(server):
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "geo.nearest_open", unit_id=UNIT_HOTEL, filter=POI, at="25:99")

    assert err.value.code == "invalid_input"


async def test_unit_context_hotel_gets_all_facades_and_floors(server):
    u = await server.deps.store.unit(UNIT_HOTEL)

    assert sorted(f.side for f in u.facades) == ["E", "W"]
    assert u.floors == tuple(range(14)) and not u.synthetic_facades and not u.extra["floors_assumed"]


async def test_unit_context_without_facades_uses_four_synthetic_sides_and_assumed_floors(server):
    u = await server.deps.store.unit(FAR_UNIT)

    assert u.synthetic_facades and [f.azimuth for f in u.facades] == [0.0, 90.0, 180.0, 270.0]
    assert u.extra["floors_assumed"] is True


async def test_unit_context_facade_unit_is_single_facade(server):
    u = await server.deps.store.unit(UNIT_E)

    assert len(u.facades) == 1 and u.facades[0].azimuth == 90 and u.facade_side == "E"


async def test_road_access_pedestrian_street_from_address_is_false(server):
    env = await run(server.deps, "geo.road_access", unit_id=UNIT_HOTEL)

    assert env["result"]["car_access"] is False and env["result"]["street"] == "Carrer Peatonal"
    assert env["result"]["road_class"] == "pedestrian" and env["evidence"]["matched_by"] == "address"
