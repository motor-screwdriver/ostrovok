"""Промпт и строгая JSON-схема Query Understanding: коды признаков и районов — enum из БД."""

from typing import Any

from odin_api.application.prompts import QUERY_UNDERSTANDING
from odin_api.domain.models import CatalogEntry, District

_SCALAR = {"type": ["boolean", "number", "string", "null"]}


def build_schema(catalog: list[CatalogEntry], districts: list[District]) -> dict[str, Any]:
    cond = {
        "type": "object",
        "additionalProperties": False,
        "required": ["feature_code", "op", "value", "detail", "source_text"],
        "properties": {
            "feature_code": {"type": "string", "enum": sorted(e.code for e in catalog)},
            "op": {"type": "string", "enum": ["eq", "neq", "lte", "gte", "in"]},
            "value": _SCALAR,
            "detail": {"type": ["string", "null"]},
            "source_text": {"type": "string"},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["must", "nice", "location", "unmapped"],
        "properties": {
            "must": {"type": "array", "items": cond},
            "nice": {"type": "array", "items": cond},
            "location": {"type": ["string", "null"], "enum": [*sorted(d.code for d in districts), None]},
            "unmapped": {"type": "array", "items": {"type": "string"}},
        },
    }


def _line(e: CatalogEntry) -> str:
    unit = f", ед.: {e.unit}" if e.unit else ""
    details = f", details: {', '.join(e.detail_keys)}" if e.detail_keys else ""
    # ponytail: 64 символа смысла, а не 120 — каталог из 68 признаков иначе не влезает в бесплатные 8000 TPM Groq
    # (оценка байты/4 + max_tokens, кириллица — 2 байта). Потолок ~75 признаков; дальше — отбор кандидатов по запросу.
    meaning = " ".join(e.description.split())[:64]
    return (
        f"- {e.code}: {e.title}; уровень {e.level}; {meaning}; "
        f"{e.value_type}{unit}{details}; default={e.default_op} {e.default_value}"
    )


def build_system(catalog: list[CatalogEntry], districts: list[District]) -> str:
    places = "; ".join(f"{d.code} = {d.name}" for d in districts) or "нет"
    return (
        QUERY_UNDERSTANDING
        + "\n\nКаталог признаков:\n"
        + "\n".join(_line(e) for e in catalog)
        + f"\n\nРайоны: {places}"
    )
