"""Строгая проверка скаляра по FeatureSpec, общая для записи и чтения."""

import math
from typing import Any

from odin_common.catalog import FeatureSpec


def valid_value(spec: FeatureSpec, value: Any) -> bool:
    return value_matches_schema(value, spec.value_schema.model_dump())


def value_matches_schema(value: Any, schema: dict[str, Any]) -> bool:
    if value is None:
        return True
    kind = schema.get("type", "boolean")
    if kind == "boolean":
        return isinstance(value, bool)
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value)
    if kind == "enum":
        return isinstance(value, str) and value in (schema.get("enum_values") or [])
    return isinstance(value, str)


def is_test_evidence(evidence: dict[str, Any]) -> bool:
    return evidence.get("answered_by") in ("simulator", "test") or evidence.get("test") is True
