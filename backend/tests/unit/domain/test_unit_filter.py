"""Этаж и сторона света в запросе (ТЗ 5.5): разбор, фильтр юнитов, скоринг."""

import pytest

from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitFilter, UnitValue
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.qu_text import tokenize
from odin_api.domain.qu_unit import attach_unit_filter
from odin_api.domain.scoring import best_match, rank
from odin_api.domain.unit_fit import unit_fit

SUN = ("sunset_view",)


def flt(parsed):
    f = parsed.unit_filter
    return None if f is None else (f.floor_from, f.floor_to, f.sides)


def test_tz_example_5_5_floor_and_side_are_understood(full_catalog, districts):
    parsed = parse_rules("с 5 этажа западная сторона закат", full_catalog, districts)

    assert [(c.feature_code, c.op, c.value) for c in parsed.must] == [("sunset_view", "eq", True)]
    assert flt(parsed) == (5, None, ["W"])
    assert parsed.unmapped == []


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("закат с 5 этажа", (5, None, [])),
        ("закат с 5-го этажа", (5, None, [])),
        ("закат с пятого этажа", (5, None, [])),
        ("закат выше 5-го этажа", (6, None, [])),  # «выше» строго
        ("закат выше 5-го", (6, None, [])),
        ("закат не ниже 3 этажа", (3, None, [])),
        ("закат не выше 3 этажа", (None, 3, [])),
        ("закат до 3 этажа", (None, 3, [])),
        ("закат ниже 3 этажа", (None, 2, [])),
        ("закат на 4 этаже", (4, 4, [])),
        ("закат, окна на запад", (None, None, ["W"])),
        ("закат, окна выходят на запад", (None, None, ["W"])),
        ("закат с западной стороны", (None, None, ["W"])),
        ("закат юго-восточный фасад", (None, None, ["SE"])),
        ("закат северо-западные окна", (None, None, ["NW"])),
        ("закат, окна на запад или юг", (None, None, ["W", "S"])),
        ("закат с 7 этажа, окна на юго-запад", (7, None, ["SW"])),
    ],
)
def test_unit_filter_phrases(full_catalog, districts, text, expected):
    parsed = parse_rules(text, full_catalog, districts)

    assert flt(parsed) == expected
    assert [c.feature_code for c in parsed.must] == ["sunset_view"]
    assert parsed.unmapped == []


@pytest.mark.parametrize(
    "text", ["закат", "в центре на западе города, закат", "до 10 минут до пляжа", "5 минут пешком"]
)
def test_no_unit_filter_without_floor_or_side(full_catalog, districts, text):
    assert parse_rules(text, full_catalog, districts).unit_filter is None


def test_floor_number_is_not_taken_by_minutes_or_distance(full_catalog, districts):
    parsed = parse_rules("до пляжа 10 минут, закат с 5 этажа", full_catalog, districts)

    assert ("walk_to_beach", "lte", 10) in [(c.feature_code, c.op, c.value) for c in parsed.must]
    assert flt(parsed) == (5, None, [])


def uv(side="W", floor_from=0, floor_to=9, from_floor=None, level="facade", code="sunset_view", value=True):
    return UnitValue(
        unit_id=f"u-{side}-{floor_to}", level=level, label="фасад", feature_code=code, value=value,
        details={} if from_floor is None else {"from_floor": from_floor}, confidence=0.9, status="known",
        observation_ids=("o1",), facade_side=side, floor_from=floor_from, floor_to=floor_to,
    )  # fmt: skip


@pytest.mark.parametrize(
    ("unit", "uf", "expected"),
    [
        (uv(), UnitFilter(sides=["W"]), (True, None)),
        (uv(side="E"), UnitFilter(sides=["W"]), (False, None)),
        (uv(side=None), UnitFilter(sides=["W"]), (False, None)),
        (uv(floor_to=9), UnitFilter(floor_from=5), (True, 5)),
        (uv(floor_to=4), UnitFilter(floor_from=5), (False, None)),  # здание ниже 5 этажа
        (uv(from_floor=7, floor_to=9), UnitFilter(floor_from=5), (True, 7)),  # закат виден с 7-го
        (uv(from_floor=7, floor_to=9), UnitFilter(floor_to=3), (False, None)),  # видно только выше просимого
        (uv(from_floor=2), UnitFilter(floor_to=3), (True, None)),
        (uv(level="hotel", side=None), UnitFilter(sides=["W"], floor_from=5), (True, None)),
    ],
)
def test_unit_fit(unit, uf, expected):
    assert unit_fit(unit, uf) == expected


def test_best_match_filters_units_and_names_floor_in_label():
    west, east = uv(side="W", from_floor=2), uv(side="E", from_floor=None)
    uf = UnitFilter(floor_from=5, sides=["W"])

    m = best_match(Condition(feature_code="sunset_view", op="eq", value=True), True, [east, west], uf)

    assert m.status == "match" and m.unit_id == west.unit_id
    assert m.unit_label == "фасад, с 5-го этажа"


def test_best_match_no_suitable_unit_is_mismatch_but_no_values_is_unknown():
    c = Condition(feature_code="sunset_view", op="eq", value=True)
    uf = UnitFilter(sides=["W"])

    assert best_match(c, True, [uv(side="E")], uf).status == "mismatch"
    assert best_match(c, True, [], uf).status == "unknown"


def test_rank_drops_hotel_without_requested_side():
    q = ParsedQuery(
        must=[Condition(feature_code="sunset_view", op="eq", value=True)], unit_filter=UnitFilter(sides=["W"])
    )
    good, bad = Candidate("h1", "A", (uv(side="W"),)), Candidate("h2", "B", (uv(side="E"),))

    assert [r.hotel_id for r in rank([good, bad], q, 10)] == ["h1"]


def test_llm_result_gets_unit_filter_and_unmapped_is_cleaned():
    parsed = ParsedQuery(unmapped=["с 5 этажа западная сторона", "ледяной каток"], parsed_by="cassette")
    text = "с 5 этажа западная сторона, ледяной каток"

    out = attach_unit_filter(parsed, text, tokenize(text))

    assert flt(out) == (5, None, ["W"])
    assert out.unmapped == ["ледяной каток"]


def test_qu_cache_key_is_versioned():
    from odin_api.application.query_understanding import _cache_key

    assert _cache_key("закат", [], []).startswith("qu5:")
