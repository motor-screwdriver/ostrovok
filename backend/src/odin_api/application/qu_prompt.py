"""Промпт и строгая JSON-схема Query Understanding: коды признаков и районов — enum из БД."""

from typing import Any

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
    unit = f", единицы: {e.unit}" if e.unit else ""
    details = f", поля details: {', '.join(e.detail_keys)}" if e.detail_keys else ""
    syn = f" (синонимы: {'; '.join(e.synonyms)})" if e.synonyms else ""
    return (
        f"- {e.code}: {e.title}{syn}; тип {e.value_type}{unit}{details}; по умолчанию {e.default_op} {e.default_value}"
    )


def build_system(catalog: list[CatalogEntry], districts: list[District]) -> str:
    places = "; ".join(f"{d.code} = {d.name}" for d in districts) or "нет"
    return (
        "Ты разбираешь запрос гостя на поиск отеля в Барселоне в условия по каталогу признаков. "
        "must — жёсткие требования, nice — пожелания («желательно», «было бы здорово»). "
        "Отрицание («не у дороги», «без шума») — op neq/eq с противоположным значением. "
        "Число с единицами — value (минуты, метры, кг); для поля details укажи detail "
        "(например, max_weight_kg: собака до 10 кг → op gte, value 10). "
        "Всё, что не ложится в каталог, положи в unmapped как короткую фразу из запроса; ничего не выдумывай. "
        "location — только код из списка районов или null.\n\nКаталог признаков:\n"
        + "\n".join(_line(e) for e in catalog)
        + f"\n\nРайоны: {places}"
    )
