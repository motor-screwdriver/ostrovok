"""Comparability, tolerance, missing evidence and qualifiers are independent of the LLM."""

from datetime import UTC, datetime

import pytest
from fakes import spec_of

from odin_agents.application.answer_rules import parse_answer
from odin_agents.application.claim_verification import _sample, claim_of
from odin_agents.domain.claim_check import decision
from odin_agents.domain.fold import Obs, fold
from odin_agents.domain.trust import Trust

NOW = datetime(2026, 10, 25, tzinfo=UTC)


@pytest.mark.parametrize(("value", "expected"), [(15, "confirmed"), (14.9, "conflict")])
def test_metro_tolerance_boundary(value, expected):
    assert decision({"value": value}, {"comparable": True, "value": 17, "tolerance": 2})[0] == expected


def test_unknown_values_and_wrong_types_are_not_conflicts():
    for stated, measured in [(None, True), (True, None), (True, 1), (float("nan"), 10)]:
        assert decision({"value": stated}, {"comparable": True, "value": measured})[0] == "insufficient_evidence"


def test_unverified_hotelier_alone_is_unknown_and_cannot_raise_confidence():
    h = Obs("h", True, "hotelier", "hotelier", 0.95, NOW)
    src = Obs("s", True, "osm", "osm_tag", 0.6, NOW)
    kwargs = dict(tolerance=0, ttl_days=365, trust=Trust({}, {}), now=NOW)
    assert fold([h], **kwargs).status == "unknown"
    assert fold([src, h], **kwargs).confidence == fold([src], **kwargs).confidence


def test_parking_qualifiers_are_not_inferred_from_general_yes():
    parsed = parse_answer(
        "Да, есть парковка", {"available": "boolean", "free": "boolean", "private": "boolean"}, "available"
    )
    assert parsed["value"] is True and parsed["fields"]["free"] is None and parsed["fields"]["private"] is None


def test_beach_metres_use_distance_instead_of_minutes():
    obs = Obs("h", 200, "hotelier", "hotelier", 0.95, NOW, evidence={"quote": "До пляжа 200 метров"})
    spec = spec_of("walk_to_beach")
    claim = claim_of(obs, spec)
    trace = {
        "tool": "route.walk_route",
        "response": {
            "source": "graphhopper",
            "method": "geo_compute",
            "source_version": "fixture",
            "result": {"minutes": 200, "distance_m": 900},
            "evidence": {"profile": "foot"},
        },
    }
    assert claim["unit"] == "m" and decision(claim, _sample(spec, claim, trace))[0] == "conflict"


@pytest.mark.parametrize(("quote", "value"), [("До метро 1 час пешком", 60), ("До пляжа 1 км", 1000)])
def test_route_claim_converts_units_explicitly(quote, value):
    code = "walk_to_metro" if "метро" in quote else "walk_to_beach"
    obs = Obs("h", 1, "hotelier", "hotelier", 0.95, NOW, evidence={"quote": quote})
    assert claim_of(obs, spec_of(code))["value"] == value


def test_named_metro_cannot_be_compared_with_a_different_nearest_station():
    obs = Obs("h", 5, "hotelier", "hotelier", 0.95, NOW, evidence={"quote": "До метро Liceu 5 минут пешком"})
    assert claim_of(obs, spec_of("walk_to_metro"))["ambiguous"] is True


def test_indoor_scope_in_original_question_cannot_be_disproved_by_outdoor_map():
    spec = spec_of("quiet_side")
    obs = Obs(
        "h",
        True,
        "hotelier",
        "hotelier",
        0.95,
        NOW,
        evidence={"quote": "Да, тихо", "question": "Тихо ли при закрытых окнах?"},
    )
    claim = {**claim_of(obs, spec), "level": "facade"}
    trace = {
        "tool": "noise.facade_noise",
        "response": {
            "source": "bcn_noise_map",
            "method": "official_dataset",
            "source_version": "fixture",
            "result": {"quiet": False, "db": 70},
            "evidence": {"period": "ln", "layer": "total"},
        },
    }
    assert decision(claim, _sample(spec, claim, trace))[0] == "insufficient_evidence"
