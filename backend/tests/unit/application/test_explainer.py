"""Объяснение: LLM допускается только с валидными ссылками, иначе шаблон."""

import json

import pytest
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

from odin_api.application.explanation import Explainer
from odin_api.domain.explain import Fact

OBS = "11111111-1111-1111-1111-111111111111"
FACTS = [Fact("quiet_side", "Тихая сторона", "match", True, details={"db": 47}, unit_label="западный фасад",
              observation_ids=(OBS,), sources=("bcn_noise_map",))]  # fmt: skip


def llm_with(sentences):
    return FakeLLM({"explanation": {"sentences": sentences}})


async def explain(llm, facts=FACTS):
    return await Explainer(llm).explain("тихий номер", "h1", "Отель", facts)


async def test_explain_valid_llm_answer_is_used():
    llm = llm_with([{"text": "Тихая западная сторона.", "observation_ids": [OBS]}])

    out = await explain(llm)

    assert out["generated_by"] == "llm"
    assert out["sentences"] == [{"text": "Тихая западная сторона.", "observation_ids": [OBS]}]
    assert out["text"] == "Тихая западная сторона."


async def test_explain_llm_gets_only_found_facts_with_observation_ids():
    llm = llm_with([{"text": "ок", "observation_ids": [OBS]}])

    await explain(llm)

    payload = json.loads(llm.requests[0].user)
    assert payload["facts"][0]["observation_ids"] == [OBS] and payload["facts"][0]["details"] == {"db": 47}
    assert llm.requests[0].replay_key == "тихий номер|h1"


@pytest.mark.parametrize(
    "sentences",
    [
        [
            {"text": "Выдумка.", "observation_ids": ["22222222-2222-2222-2222-222222222222"]}
        ],  # несуществующее наблюдение
        [{"text": "Без ссылки.", "observation_ids": []}],
        [{"text": "Хорошо.", "observation_ids": [OBS]}, {"text": "Без ссылки.", "observation_ids": []}],
    ],
)
async def test_explain_invalid_references_fall_back_to_template(sentences):
    out = await explain(llm_with(sentences))

    assert out["generated_by"] == "template"
    assert out["text"].startswith("Тихая сторона: ночью 47 дБ по официальной карте шума")
    assert all(s["observation_ids"] == [OBS] for s in out["sentences"])


async def test_explain_llm_unavailable_uses_template():
    out = await explain(FakeLLM({"explanation": LLMUnavailable("нет ключа")}))

    assert out["generated_by"] == "template"


async def test_explain_without_observations_does_not_call_llm():
    llm = llm_with([{"text": "x", "observation_ids": [OBS]}])

    out = await explain(llm, [Fact("quiet_side", "Тихая сторона", "unknown")])

    assert llm.requests == [] and out["text"] == "Нет данных: Тихая сторона."
