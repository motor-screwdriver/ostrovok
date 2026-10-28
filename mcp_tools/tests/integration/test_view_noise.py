"""view-mcp и noise-mcp на синтетическом растре (дом 44.8 м, стены 30 м в ~100 м на восток и ~50 м на запад)."""

import copy
from pathlib import Path

import pytest

from odin_mcp.domain.model import ToolFailure
from odin_mcp.infrastructure.rasters import FileRasters
from tests.support.helpers import run
from tests.support.world_db import FAR_UNIT, UNIT_E, UNIT_HOTEL, UNIT_W


async def test_sea_view_east_facade_opens_exactly_above_the_wall(server):
    r = (await run(server.deps, "view.visibility", unit_id=UNIT_E, target="sea"))["result"]

    shares = {x["floor"]: x["share"] for x in r["by_floor"]}
    # линия до далёкого моря (5 км) идёт над стеной 30 м (в 102 м) при высоте глаз > 30/(1−102/5000) ≈ 30.6 м:
    # этаж 9 (30.3 м) ещё закрыт, этаж 10 (33.5 м) уже видит
    assert r["visible"] and r["from_floor"] == 10
    assert shares[9] == 0.0 and shares[10] > 0.9 and r["share"] == shares[13]
    assert r["facade_side"] == "E" and len(r["by_floor"]) == 14


async def test_sea_view_east_blockers_are_the_wall_below_threshold_floor(server):
    ev = (await run(server.deps, "view.visibility", unit_id=UNIT_E, target="sea"))["evidence"]

    # этаж 9 (ниже порога 10) упирается в стену 30 м в ~100 м; центральный луч идёт строго на восток
    assert 1 <= len(ev["blockers"]) <= 5
    centre = min(ev["blockers"], key=lambda b: abs(b["azimuth_deg"] - ev["facade_azimuth"]))
    assert centre["height_m"] == 30.0 and centre["distance_m"] == pytest.approx(101, abs=3)
    assert centre["lat"] == pytest.approx(41.385, abs=0.01) and centre["lon"] > 2.1


async def test_blockers_empty_when_nothing_blocks_or_no_sea_view(server):
    west = (await run(server.deps, "view.visibility", unit_id=UNIT_W, target="sea"))["evidence"]
    sector = await run(server.deps, "view.visibility", unit_id=UNIT_E, target="azimuth_sector", sector=[60, 120])

    assert west["blockers"]  # моря нет — верхний этаж упирается в стену на западе
    assert all(b["height_m"] >= 3 for b in sector["evidence"]["blockers"])


async def test_sea_view_west_facade_sees_no_sea(server):
    r = (await run(server.deps, "view.visibility", unit_id=UNIT_W, target="sea"))["result"]

    assert (r["visible"], r["from_floor"], r["share"]) == (False, None, 0.0)


async def test_sea_view_hotel_unit_returns_best_facade(server):
    r = await run(server.deps, "view.visibility", unit_id=UNIT_HOTEL, target="sea")

    assert r["result"]["facade_side"] == "E" and r["result"]["from_floor"] == 10
    assert r["evidence"]["facades_checked"] == 2


async def test_sea_view_min_share_above_one_is_never_visible(server):
    r = (await run(server.deps, "view.visibility", unit_id=UNIT_E, target="sea", min_share=1.5))["result"]

    assert r["visible"] is False and r["share"] > 0.9


async def test_sector_view_counts_open_horizon_rays(server):
    r = (await run(server.deps, "view.visibility", unit_id=UNIT_E, target="azimuth_sector", sector=[60, 120]))["result"]

    assert (
        r["by_floor"][0]["share"] == 0.0 and 7 <= r["from_floor"] <= 9
    )  # закрыто стеной 30 м, открывается около 27–29 м


async def test_sector_view_outside_facade_window_is_zero(server):
    r = (await run(server.deps, "view.visibility", unit_id=UNIT_E, target="azimuth_sector", sector=[200, 250]))[
        "result"
    ]

    assert r["share"] == 0.0 and r["visible"] is False


async def test_sector_target_without_sector_is_invalid(server):
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "view.visibility", unit_id=UNIT_E, target="azimuth_sector")

    assert err.value.code == "invalid_input"


async def test_landmark_visibility_is_bounded_and_not_decreasing_with_floor(server):
    r = (await run(server.deps, "view.visibility", unit_id=UNIT_HOTEL, target="landmark", landmark="montjuic"))[
        "result"
    ]

    shares = [x["share"] for x in r["by_floor"]]
    assert all(0.0 <= s <= 1.0 for s in shares) and shares == sorted(shares)


async def test_sunset_west_facade_visible_all_year_from_floor_above_wall(server):
    r = (await run(server.deps, "view.sun_events", unit_id=UNIT_W, event="sunset"))["result"]

    assert r["visible"] and r["months_visible"] == list(range(1, 13))
    assert r["from_floor"] == 9  # стена 30 м в ~50 м: горизонт < 2° с 28.3 м → этаж 9 (30.3 м)
    assert r["over_sea"] is False
    june = next(m for m in r["by_month"] if m["month"] == 6)
    assert june["azimuth_deg"] == pytest.approx(302, abs=2) and next(m for m in r["by_month"] if m["month"] == 12)[
        "azimuth_deg"
    ] == pytest.approx(238, abs=2)

    ev = (await run(server.deps, "view.sun_events", unit_id=UNIT_W, event="sunset"))["evidence"]
    assert ev["azimuths"]["6"] == pytest.approx(302, abs=2) and ev["azimuths"]["12"] == pytest.approx(238, abs=2)
    assert sorted(int(k) for k in ev["azimuths"]) == list(range(1, 13))


async def test_sunset_east_facade_never_sees_sunset(server):
    r = (await run(server.deps, "view.sun_events", unit_id=UNIT_E, event="sunset"))["result"]

    assert r["visible"] is False and r["months_visible"] == [] and r["from_floor"] is None


async def test_sunset_months_filter_and_hotel_best_facade(server):
    r = await run(server.deps, "view.sun_events", unit_id=UNIT_HOTEL, event="sunset", months=[6, 12])

    assert [m["month"] for m in r["result"]["by_month"]] == [6, 12] and r["result"]["facade_side"] == "W"


async def test_sunrise_east_over_sea_when_top_floor_sees_sea(server):
    r = (await run(server.deps, "view.sun_events", unit_id=UNIT_E, event="sunrise"))["result"]

    assert r["visible"] and r["over_sea"] is True and 7 <= r["from_floor"] <= 9


async def test_sky_openness_ratio_matches_wall_height_over_street_width(server):
    east = (await run(server.deps, "view.sky_openness", unit_id=UNIT_E, floor=0))["result"]
    west = (await run(server.deps, "view.sky_openness", unit_id=UNIT_W, floor=0))["result"]

    assert east["canyon_ratio"] == pytest.approx(0.3, abs=0.05) and west["canyon_ratio"] == pytest.approx(0.6, abs=0.08)
    assert 0.0 < west["sky_view_factor"] < east["sky_view_factor"] <= 1.0  # напротив ближе стена — неба меньше


async def test_view_unit_outside_raster_is_out_of_region(server):
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "view.visibility", unit_id=FAR_UNIT, target="sea")

    assert err.value.code == "out_of_region"


async def test_view_without_raster_files_is_source_unavailable(server, tmp_path: Path):
    deps = copy.copy(server.deps)
    deps.rasters = FileRasters(tmp_path)

    with pytest.raises(ToolFailure) as err:
        await run(deps, "view.visibility", unit_id=UNIT_E, target="sea")

    assert err.value.code == "source_unavailable"


async def test_noise_proxy_shielded_road_is_quieter_than_exposed_one(server):
    east = await run(server.deps, "noise.noise_proxy", unit_id=UNIT_E)  # primary-дорога за зданием (на западе)
    west = await run(server.deps, "noise.noise_proxy", unit_id=UNIT_W)  # дорога прямо перед фасадом

    assert east["evidence"]["road_behind_building"] is True and west["evidence"]["road_behind_building"] is False
    assert east["result"]["db_estimate"] < west["result"]["db_estimate"]
    assert west["result"]["quiet"] is False and east["result"]["bars_100m"] == 2
    assert west["result"]["nearest_major_road_m"] == pytest.approx(79, abs=1) and west["result"][
        "railway_m"
    ] == pytest.approx(321, abs=1)


async def test_facade_noise_period_layer_and_distance(server):
    lden = (await run(server.deps, "noise.facade_noise", unit_id=UNIT_E, period="lden"))["result"]

    assert (lden["db"], lden["band"], lden["quiet"]) == (62.0, "60-65", False)
    assert lden["distance_m"] == pytest.approx(0, abs=0.01)


async def test_facade_noise_layer_absent_on_known_facade_is_not_an_error(server):
    """Слой досуги не выделяет фасад — это «источник не моделируется», а не отказ карты."""
    r = (await run(server.deps, "noise.facade_noise", unit_id=UNIT_E, layer="leisure"))["result"]

    assert (r["db"], r["band"], r["quiet"], r["layer_absent"]) == (None, None, None, True)
    assert r["distance_m"] == pytest.approx(0, abs=0.01)


async def test_facade_noise_far_from_any_facade_is_not_found(server):
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "noise.facade_noise", unit_id=FAR_UNIT)

    assert err.value.code == "not_found"


async def test_landmark_by_name_is_resolved_in_wikidata(server):
    env = await run(server.deps, "view.visibility", unit_id=UNIT_HOTEL, target="landmark", landmark="Torre Test")

    r = env["result"]
    assert r["visible"] and r["facade_side"] == "E" and r["from_floor"] > 0  # нижние этажи закрывает стена
    assert env["evidence"]["landmark_qid"] == "Q999" and env["evidence"]["landmark_top_m"] == 100.0


async def test_ev_chargers_nearest_from_osm_and_open_charge_map(server):
    env = await run(server.deps, "city.ev_chargers", unit_id=UNIT_HOTEL)
    r, ev = env["result"], env["evidence"]

    assert 100 < ev["ocm_nearest_m"] < 125 and ev["osm_nearest_m"] is not None  # «Parking Test» в фейке OCM
    assert r["nearest_m"] == min(ev["osm_nearest_m"], ev["ocm_nearest_m"])
    assert r["found_by"] == ("osm" if ev["osm_nearest_m"] <= ev["ocm_nearest_m"] else "openchargemap")
    assert env["source"] == "osm+openchargemap" and ev["ocm_count"] == 1 and ev["ocm_skipped"] is None


async def test_ev_chargers_without_key_answers_by_osm_only(server):
    deps = copy.copy(server.deps)
    deps.keys = {}

    env = await run(deps, "city.ev_chargers", unit_id=UNIT_HOTEL)

    assert env["source"] == "osm" and env["evidence"]["ocm_skipped"] == "нет ключа OPENCHARGEMAP_API_KEY"
    r = env["result"]
    assert (r["found_by"], r["nearest_m"]) == ("osm", env["evidence"]["osm_nearest_m"]) and r["count"] == 1
