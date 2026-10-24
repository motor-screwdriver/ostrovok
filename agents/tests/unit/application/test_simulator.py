import random

import pytest
from fakes import spec_of

from odin_agents.application.answer_rules import parse_answer
from odin_agents.application.simulator import ERROR_SHARE, VAGUE_SHARE, persona_answer


def answers(code, truth, n=2000):
    spec = spec_of(code)
    return [persona_answer(spec, truth, random.Random(i)) for i in range(n)]


def test_persona_answer_is_deterministic_for_same_seed() -> None:
    spec = spec_of("pets_allowed")

    assert persona_answer(spec, True, random.Random(7)) == persona_answer(spec, True, random.Random(7))


def test_persona_mode_shares_match_configuration() -> None:
    modes = [m for _, m in answers("pets_allowed", True)]
    share = {m: modes.count(m) / len(modes) for m in ("vague", "wrong", "exact")}

    assert share["vague"] == pytest.approx(VAGUE_SHARE, abs=0.03)
    assert share["wrong"] == pytest.approx(ERROR_SHARE - VAGUE_SHARE, abs=0.03)
    assert share["exact"] > 0.8


def test_persona_exact_boolean_answers_are_understood_by_rules_and_match_truth() -> None:
    fields = {"allowed": "boolean", "species": "list[string]", "max_weight_kg": "number", "fee_eur_per_night": "number"}
    for truth in (True, False):
        for text, mode in answers("pets_allowed", truth, 300):
            parsed = parse_answer(text, fields, "allowed")
            if mode == "exact":
                assert parsed["value"] is truth, text
            if mode == "vague":
                assert parsed["understood"] is False, text


def test_persona_wrong_mode_flips_boolean_truth() -> None:
    wrong = [t for t, m in answers("quiet_side", True) if m == "wrong"]

    assert wrong and all(parse_answer(t, {"quiet": "boolean"}, "quiet")["value"] is False for t in wrong)


def test_persona_numeric_truth_is_stated_with_units_and_wrong_mode_distorts() -> None:
    out = answers("walk_to_beach", 10, 300)

    assert {t for t, m in out if m == "exact"} == {"Примерно 10 min."}
    assert {t for t, m in out if m == "wrong"} == {"Примерно 15 min."}


def test_rooms_facing_answer_names_a_range_that_rules_can_parse() -> None:
    spec = spec_of("rooms_facing")
    text, mode = persona_answer(spec, "501-510", random.Random(1000))  # режим exact

    assert mode == "exact"
    assert parse_answer(text, {"rooms": "string"}, "rooms")["value"] == "501-510"
