"""Запись каталога (FeatureSpec из БД) → срез для Query Understanding и скоринга."""

from typing import Any

from odin_api.domain.models import CatalogEntry


def to_entry(code: str, spec: dict[str, Any]) -> CatalogEntry:
    schema = spec.get("value_schema") or {}
    query = spec.get("query") or {}
    default = query.get("default_value", True)
    if isinstance(default, float) and default.is_integer():
        default = int(default)  # yaml/pydantic дают 15.0 — в ответе API нужно 15
    props = (schema.get("details_schema") or {}).get("properties") or {}
    return CatalogEntry(
        code=code,
        description=spec.get("description_ru") or "",
        title=spec.get("title_ru") or code,
        value_type=schema.get("type") or "boolean",
        unit=schema.get("unit"),
        level=spec.get("level") or "hotel",
        synonyms=tuple(query.get("synonyms_ru") or ()),
        default_op=query.get("default_op") or "eq",
        default_value=default,
        negation_op=query.get("negation_op"),
        detail_keys=tuple(props),
        group=spec.get("group") or "",
        composite_of=tuple(spec.get("composite_of") or ()),
        attention=bool(spec.get("attention")),
    )
