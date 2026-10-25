"""Объяснение выбора: LLM видит только найденные факты с id наблюдений; ответ проверяет валидатор,
иначе (или без LLM) — шаблон из тех же фактов."""

import json
from typing import Any

import structlog
from odin_common.llm import LLMPort, LLMRequest, LLMUnavailable, normalize_text
from odin_common.llm.policy import require_fallback

from odin_api.application.prompts import EXPLANATION as SYSTEM
from odin_api.domain.explain import Fact, Sentence, template, validate_sentences
from odin_api.domain.models import CatalogEntry, Match

log = structlog.get_logger()
SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["sentences"],
    "properties": {
        "sentences": {
            "type": "array",
            "minItems": 1,
            "maxItems": 3,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["text", "observation_ids"],
                "properties": {
                    "text": {"type": "string"},
                    "observation_ids": {"type": "array", "minItems": 1, "items": {"type": "string"}},
                },
            },
        }
    },
}


def to_facts(matches: tuple[Match, ...], catalog: dict[str, CatalogEntry], sources: dict[str, str]) -> list[Fact]:
    facts = []
    for m in matches:
        entry = catalog.get(m.feature_code)
        facts.append(
            Fact(
                feature_code=m.feature_code,
                title=entry.title if entry else m.feature_code,
                status=m.status,
                value=m.value,
                value_unit=entry.unit if entry else None,
                details=m.details,
                unit_label=m.unit_label,
                observation_ids=m.observation_ids,
                sources=tuple(dict.fromkeys(sources[i] for i in m.observation_ids if i in sources)),
            )
        )
    return facts


class Explainer:
    def __init__(self, llm: LLMPort) -> None:
        self.llm = llm

    async def explain(self, query: str, hotel_id: str, hotel_name: str, facts: list[Fact]) -> dict[str, Any]:
        allowed = {i for f in facts for i in f.observation_ids}
        if allowed:
            sentences, by = await self._from_llm(query, hotel_id, hotel_name, facts, allowed)
            if sentences:
                return _view(" ".join(s.text for s in sentences), sentences, by)
        return fallback(facts)

    async def _from_llm(
        self, query: str, hotel_id: str, hotel_name: str, facts: list[Fact], allowed: set[str]
    ) -> tuple[list[Sentence] | None, str]:
        payload = {
            "query": query,
            "hotel": hotel_name,
            "facts": [
                {
                    "feature": f.title,
                    "status": f.status,
                    "value": f.value,
                    "unit": f.value_unit,
                    "details": f.details,
                    "unit_label": f.unit_label,
                    "observation_ids": list(f.observation_ids),
                }
                for f in facts
            ],
        }
        request = LLMRequest(
            purpose="explanation",
            tier="fast",
            system=SYSTEM,
            user=json.dumps(payload, ensure_ascii=False),
            schema=SCHEMA,
            replay_key=f"{normalize_text(query)}|{hotel_id}",
            max_tokens=600,
        )
        try:
            result = await self.llm.complete_json(request)
        except LLMUnavailable as exc:
            require_fallback(str(exc))
            return None, "template"
        sentences = validate_sentences(result.data, allowed)
        if sentences is None:
            log.warning("explanation_rejected", hotel_id=hotel_id)
        return sentences, "cassette" if result.from_cassette else "llm"


def fallback(facts: list[Fact]) -> dict[str, Any]:
    require_fallback("Explanation не вернул проверенное объяснение")
    text, sentences = template(facts)
    return _view(text, sentences, "template")


def _view(text: str, sentences: list[Sentence], by: str) -> dict[str, Any]:
    return {
        "text": text,
        "sentences": [{"text": s.text, "observation_ids": list(s.observation_ids)} for s in sentences],
        "generated_by": by,
    }


class FactExplainer(Explainer):
    """Основное объяснение из наблюдений: без генерации и без обращения к LLM."""

    async def explain(self, query: str, hotel_id: str, hotel_name: str, facts: list[Fact]) -> dict[str, Any]:
        text, sentences = template(facts)
        return _view(text, sentences, "template")
