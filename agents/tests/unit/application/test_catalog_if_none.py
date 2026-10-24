from fakes import spec_of
from odin_common.catalog import ToolHint, unit_level

from odin_agents.application.plan import _carry_if_none

CODES = [
    "night_pharmacy",
    "store_24h",
    "late_food",
    "cafe_nearby",
    "kids_playground",
    "park_nearby",
    "pediatric_hospital",
]


def test_if_none_value_equals_search_radius() -> None:
    for code in CODES:
        hint = spec_of(code).tool_hints[0]
        assert hint.if_none is not None and hint.if_none.value == hint.args["radius_m"], code
        assert hint.if_none.details == {"beyond_radius": True}


def test_empty_if_none_is_not_serialized() -> None:
    assert "if_none" not in ToolHint(tool="geo.nearest", value_path="result.x").model_dump(mode="json")
    assert "if_none" in spec_of("late_food").tool_hints[0].model_dump(mode="json")


def test_llm_plan_inherits_if_none_from_catalog_hint() -> None:
    spec = spec_of("late_food")
    bare = spec.tool_hints[0].model_copy(update={"if_none": None})
    assert _carry_if_none([bare], spec)[0].if_none == spec.tool_hints[0].if_none


def test_unit_level_maps_region_and_area_to_hotel() -> None:
    assert (unit_level("region"), unit_level("area"), unit_level("room")) == ("hotel", "hotel", "room")
