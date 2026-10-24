"""Общий вопрос о конфликте для признака без ask_hotelier и разбор ответа по value_schema."""

import pytest
from fakes import spec_of
from odin_common.llm.fake import FakeLLM

from odin_agents.application.hotelier_text import compose_question, generic_conflict_question, match_enum, parse_reply
from odin_agents.application.llm_call import Budget

BUDGET = Budget(8, 20_000, 5.0, 1)
CONFLICT = {"values": [{"source": "catastro", "value": 6}, {"source": "osm", "value": 4}]}


def test_generic_question_lists_sources_and_values() -> None:
    q = generic_conflict_question(spec_of("floors"), "отель", CONFLICT)

    assert q.startswith("Источники расходятся: catastro — 6; osm — 4.") and "этажность" in q


async def test_compose_question_without_ask_hotelier_uses_template_without_llm() -> None:
    llm = FakeLLM()
    q, by = await compose_question(llm, spec_of("floors"), "отель", CONFLICT, BUDGET)

    assert by == "template" and "Источники расходятся" in q and not llm.requests


async def test_number_answer_is_parsed_by_value_schema() -> None:
    p = await parse_reply(FakeLLM(), spec_of("floors"), "q", "Шесть этажей? нет, их 6.", BUDGET)

    assert (p["understood"], p["value"]) == (True, 6)


async def test_enum_answer_must_name_an_allowed_value() -> None:
    spec = spec_of("tourist_crowd")
    allowed = spec.value_schema.enum_values
    assert allowed
    ok = await parse_reply(FakeLLM(), spec, "q", f"Скорее {allowed[0]}.", BUDGET)
    bad = await parse_reply(FakeLLM(), spec, "q", "Не знаю, народу много.", BUDGET)

    assert (ok["understood"], ok["value"]) == (True, allowed[0])
    assert bad["understood"] is False and bad["value"] is None


@pytest.mark.parametrize(("text", "expected"), [("Это high!", "high"), ("low или high", None), ("ничего", None)])
def test_match_enum_needs_exactly_one_value(text, expected) -> None:
    assert match_enum(text, ["low", "medium", "high"]) == expected
