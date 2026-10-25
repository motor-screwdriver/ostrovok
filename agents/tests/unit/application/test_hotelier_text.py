"""Агент отельера: вопрос и разбор ответа (LLM со строгой схемой, фолбэк — правила)."""

import pytest
from fakes import spec_of
from odin_common.llm.fake import FakeLLM

from odin_agents.application.hotelier_text import compose_question, fmt_value, parse_reply, template_question
from odin_agents.application.llm_call import Budget
from odin_agents.application.ports import DeadLetter

PETS = spec_of("pets_allowed")
FULL = {"allowed": True, "species": ["собаки"], "max_weight_kg": 8, "fee_eur_per_night": 15}


def reply(**over: object) -> dict[str, object]:
    return {"understood": True, "note": "", "fields": {**FULL, **over}}


@pytest.mark.parametrize(("v", "text"), [(True, "да"), (False, "нет"), (None, "нет данных"), (3.5, "3.5")])
def test_fmt_value_maps_booleans_and_missing(v, text) -> None:
    assert fmt_value(v) == text


def test_template_question_appends_conflicting_sources_with_values() -> None:
    conflict = {"values": [{"source": "osm", "value": True}, {"source": "official", "value": False}]}

    q = template_question(PETS.ask_hotelier, "", conflict)  # type: ignore[arg-type]

    assert q.startswith("Можно ли остановиться")
    assert "osm — да; official — нет" in q


def test_template_question_without_conflict_has_no_suffix() -> None:
    assert "расходятся" not in template_question(PETS.ask_hotelier, "", {"values": []})  # type: ignore[arg-type]


async def test_compose_question_llm_text_is_used() -> None:
    llm = FakeLLM({"hotelier_question": {"question": "Скажите, принимаете ли вы гостей с питомцами?"}})

    q, by = await compose_question(llm, PETS, "", None, Budget())

    assert by == "llm" and q.startswith("Скажите")


@pytest.mark.parametrize("bad", ["коротко", "я" * 601])
async def test_compose_question_out_of_range_length_falls_to_dead_letter(bad: str) -> None:
    llm = FakeLLM({"hotelier_question": {"question": bad}})

    with pytest.raises(DeadLetter):
        await compose_question(llm, PETS, "", None, Budget(llm_attempts=2))


async def test_compose_question_llm_unavailable_uses_template() -> None:
    q, by = await compose_question(FakeLLM(), PETS, "", None, Budget())

    assert by == "template" and q.startswith("Можно ли остановиться")


async def test_parse_reply_llm_splits_kind_weight_and_price() -> None:
    llm = FakeLLM({"hotelier_parse": reply()})

    r = await parse_reply(llm, PETS, "q", "да, но только маленькие собаки до 8 кг, 15 € в сутки", Budget())

    assert r["parser"] == "llm" and r["value"] is True and r["understood"] is True
    assert r["details"] == {"species": ["собаки"], "max_weight_kg": 8, "fee_eur_per_night": 15}


async def test_parse_reply_not_understood_ignores_value() -> None:
    llm = FakeLLM({"hotelier_parse": {**reply(), "understood": False}})

    r = await parse_reply(llm, PETS, "q", "не знаю", Budget())

    assert r["understood"] is False and r["value"] is None


async def test_parse_reply_llm_wrong_field_set_is_retried_then_dead_letter() -> None:
    llm = FakeLLM({"hotelier_parse": {"understood": True, "note": "", "fields": {"allowed": True}}})

    with pytest.raises(DeadLetter):
        await parse_reply(llm, PETS, "q", "да", Budget(llm_attempts=2))
    assert len(llm.requests) == 2 and "отклонён" in llm.requests[1].user


async def test_parse_reply_llm_non_boolean_value_is_rejected() -> None:
    llm = FakeLLM({"hotelier_parse": reply(allowed="возможно")})

    result = await parse_reply(llm, PETS, "q", "возможно", Budget(llm_attempts=1))
    assert result["understood"] is False and llm.requests == []


async def test_parse_reply_llm_unavailable_falls_back_to_rules() -> None:
    r = await parse_reply(FakeLLM(), PETS, "q", "нет, животных не принимаем", Budget())

    assert r["parser"] == "rules" and r["value"] is False
