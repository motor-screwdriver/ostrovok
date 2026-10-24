"""Вся выдача за один вызов, изоляция источников отелей, отсутствие фактов и дедлайны."""

import asyncio
from unittest.mock import AsyncMock

import pytest
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

from odin_api.application.batch_explanation import BatchExplainer, explain_batch
from odin_api.domain.explain import Fact


def hotels():
    return {
        "h1": ("Один", [Fact("metro", "До метро", "match", 8, observation_ids=("o1",))]),
        "h2": ("Два", [Fact("metro", "До метро", "match", 5, observation_ids=("o2",))]),
    }


def answer(ids=("o1", "o2")):
    return {
        hid: {"sentences": [{"text": "До метро пешком.", "observation_ids": [oid]}]}
        for hid, oid in zip(("h1", "h2"), ids, strict=True)
    }


async def test_all_hotels_explained_with_one_call_and_unverified_conditions_visible(monkeypatch):
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    llm = FakeLLM({"explanation_batch": answer()})
    out = await BatchExplainer(llm).explain_many("метро и тень в номере", hotels(), ["тень в номере"])
    assert len(llm.requests) == 1
    assert all(v["generated_by"] == "llm" and "Не проверено: тень в номере" in v["text"] for v in out.values())
    assert out["h1"]["sentences"][0]["observation_ids"] == ["o1"]


async def test_cross_hotel_observation_ids_rejected(monkeypatch):
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    llm = FakeLLM({"explanation_batch": answer(("o2", "o1"))})
    with pytest.raises(LLMUnavailable, match=r"Schema|ссылки"):
        await BatchExplainer(llm).explain_many("метро", hotels(), [])


async def test_no_observations_is_reported_without_llm_or_fallback(monkeypatch):
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    llm = FakeLLM()
    out = await BatchExplainer(llm).explain_many("метро", {"h1": ("Один", [Fact("metro", "До метро", "unknown")])}, [])
    assert "нет подтверждённых данных" in out["h1"]["text"]
    assert out["h1"]["sentences"] == [] and llm.requests == []


async def test_provider_failure_does_not_enable_rules(monkeypatch):
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    with pytest.raises(LLMUnavailable, match="HTTP 429"):
        await BatchExplainer(FakeLLM({"explanation_batch": LLMUnavailable("HTTP 429")})).explain_many(
            "метро", hotels(), []
        )


async def test_batch_deadline_becomes_llm_error(monkeypatch):
    monkeypatch.setenv("LLM_FALLBACK_ENABLED", "0")
    monkeypatch.setattr("odin_api.application.batch_explanation.asyncio.wait_for", AsyncMock(side_effect=TimeoutError))
    explainer = BatchExplainer(FakeLLM())
    # Future предотвращает создание незапущенной корутины в подменённом wait_for.
    monkeypatch.setattr(explainer, "explain_many", lambda *args: asyncio.get_running_loop().create_future())
    with pytest.raises(LLMUnavailable, match="время ожидания"):
        await explain_batch(explainer, "метро", hotels(), [])
