"""Ответы формы проверяются локально и не расходуют API; типы не приводятся молча."""

import json

from fakes import spec_of
from odin_common.llm.fake import FakeLLM

from odin_agents.application.hotelier_text import compose_question, parse_reply
from odin_agents.application.llm_call import Budget


async def test_typed_form_reply_keeps_false_and_numeric_details_without_llm():
    spec = spec_of("pets_allowed")
    fields = dict.fromkeys(spec.ask_hotelier.fields)
    fields.update(allowed=False, max_weight_kg=10)
    # Имя основного поля определяет каталог, а не код формы.
    fields[spec.ask_hotelier.value_field] = False
    llm = FakeLLM()
    result = await parse_reply(llm, spec, "С собакой?", json.dumps({"hotelier_fields": fields}), Budget())
    assert result["understood"] is True and result["value"] is False
    assert result["details"]["max_weight_kg"] == 10
    assert llm.requests == []


async def test_malformed_form_does_not_become_a_positive_fact_or_call_llm():
    spec = spec_of("pets_allowed")
    fields = dict.fromkeys(spec.ask_hotelier.fields)
    fields[spec.ask_hotelier.value_field] = "true"
    llm = FakeLLM()
    result = await parse_reply(llm, spec, "С собакой?", json.dumps({"hotelier_fields": fields}), Budget())
    assert result["understood"] is False and result["value"] is None
    assert llm.requests == []


async def test_catalog_question_does_not_need_rephrasing_call():
    llm = FakeLLM()
    question, by = await compose_question(llm, spec_of("pets_allowed"), "отель", None, Budget(), rephrase=False)
    assert question and by == "template" and llm.requests == []
