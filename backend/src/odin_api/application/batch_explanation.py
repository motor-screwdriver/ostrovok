"""Один LLM-вызов на всю выдачу, со ссылками только на факты конкретного отеля."""

import asyncio
import json
from copy import deepcopy
from dataclasses import asdict
from typing import Any

from odin_common.llm import LLMRequest, LLMUnavailable
from odin_common.llm.policy import require_fallback
from odin_common.llm.validation import validate_data

from odin_api.application.explanation import SCHEMA, Explainer, _view, fallback
from odin_api.application.prompts import EXPLANATION
from odin_api.domain.explain import Fact, validate_sentences

HotelFacts = dict[str, tuple[str, list[Fact]]]


class BatchExplainer(Explainer):
    async def explain_many(self, query: str, hotels: HotelFacts, unmapped: list[str]) -> dict[str, dict[str, Any]]:
        known = {hid: item for hid, item in hotels.items() if any(f.observation_ids for f in item[1])}
        # Отсутствие измерений — состояние данных, а не отказ LLM. Не просим модель выдумать обоснование.
        out = {hid: _missing(facts, unmapped) for hid, (_, facts) in hotels.items() if hid not in known}
        if not known:
            return out
        try:
            out.update(await self._generate(query, known, unmapped))
        except LLMUnavailable as exc:
            require_fallback(str(exc))
            out.update({hid: fallback(facts) for hid, (_, facts) in known.items()})
        return out

    async def _generate(self, query: str, hotels: HotelFacts, unmapped: list[str]) -> dict[str, dict[str, Any]]:
        schema = _schema(hotels)
        payload = {
            "query": query,
            "unverified_requirements": unmapped,
            "hotels": {
                hid: {"name": name, "facts": [asdict(f) for f in facts]} for hid, (name, facts) in hotels.items()
            },
        }
        req = LLMRequest(
            purpose="explanation_batch",
            tier="fast",
            system=EXPLANATION + " Ответ — объект по hotel_id. По одному короткому предложению на отель. "
            "Не смешивай наблюдения разных отелей. unverified_requirements пока не проверены; "
            "не называй отель подходящим по всем условиям, если есть непроверенные требования.",
            user=json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
            schema=schema,
            max_tokens=min(2400, 240 * len(hotels)),
        )
        res = await self.llm.complete_json(req)
        validate_data(res.data, schema)
        return _validated(res.data, hotels, "cassette" if res.from_cassette else "llm", unmapped)


def _validated(data: dict[str, Any], hotels: HotelFacts, by: str, unmapped: list[str]) -> dict[str, dict[str, Any]]:
    out = {}
    for hid, (_, facts) in hotels.items():
        allowed = {i for f in facts for i in f.observation_ids}
        sentences = validate_sentences(data[hid], allowed)
        if not sentences:
            raise LLMUnavailable("Объяснение содержит неподтверждённые ссылки на наблюдения")
        text = " ".join(s.text for s in sentences)
        if unmapped:
            text += " Не проверено: " + "; ".join(unmapped) + "."
        out[hid] = _view(text, sentences, by)
    return out


def _missing(facts: list[Fact], unmapped: list[str]) -> dict[str, Any]:
    titles = list(dict.fromkeys([f.title for f in facts] + unmapped))
    text = "Пока нет подтверждённых данных" + (": " + "; ".join(titles) if titles else " по условиям запроса") + "."
    return _view(text, [], "template")


async def explain_batch(
    explainer: BatchExplainer, query: str, hotels: HotelFacts, unmapped: list[str]
) -> dict[str, dict[str, Any]]:
    try:
        return await asyncio.wait_for(explainer.explain_many(query, hotels, unmapped), 12.0)
    except TimeoutError:
        require_fallback("Превышено время ожидания общего объяснения LLM")
        return {hid: fallback(facts) for hid, (_, facts) in hotels.items()}


def _schema(hotels: HotelFacts) -> dict[str, Any]:
    properties = {}
    for hid, (_, facts) in hotels.items():
        item = deepcopy(SCHEMA)
        ids = sorted({oid for fact in facts for oid in fact.observation_ids})
        sentence = item["properties"]["sentences"]["items"]["properties"]
        sentence["observation_ids"]["items"] = {"type": "string", "enum": ids}
        sentence["text"].update(minLength=1, maxLength=400)
        properties[hid] = item
    return {"type": "object", "additionalProperties": False, "required": list(hotels), "properties": properties}
