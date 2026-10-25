"""Ошибочная типизация поля вопроса не меняет тип факта."""

import json

import pytest
from fakes import spec_of
from odin_common.catalog import AskHotelier
from odin_common.llm.fake import FakeLLM

from odin_agents.application.hotelier_text import ask_fields, parse_reply
from odin_agents.application.llm_call import Budget


def broken_spec():
    return spec_of("breakfast").model_copy(
        update={
            "ask_hotelier": AskHotelier(
                template_ru="Подтвердите наличие завтрака",
                fields={"has_room": "Да/Нет, есть ли такая комната"},
                value_field="has_room",
            )
        }
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Да, у нас есть завтрак.", True),
        ("Нет, завтрака нет.", False),
        ("Не знаю, уточню.", None),
        ("Да, завтрака нет.", None),
    ],
)
async def test_boolean_value_follows_schema_instead_of_field_description(text, expected):
    spec = broken_spec()
    assert ask_fields(spec) == ({"has_room": "boolean"}, "has_room")
    parsed = await parse_reply(FakeLLM(), spec, "Завтрак?", text, Budget())
    assert parsed["value"] is expected and parsed["understood"] is (expected is not None)


async def test_untyped_form_is_rejected_even_when_catalog_field_is_a_description():
    llm = FakeLLM()
    parsed = await parse_reply(
        llm, broken_spec(), "Завтрак?", json.dumps({"hotelier_fields": {"has_room": "Да, есть."}}), Budget()
    )
    assert parsed["value"] is None and not parsed["understood"] and not llm.requests
