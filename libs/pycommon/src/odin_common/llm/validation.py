"""Локальная проверка JSON обязательна для live, кэша и старых кассет."""

import json
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError

from odin_common.llm.types import LLMUnavailable


def validate_data(data: Any, schema: dict[str, Any]) -> dict[str, Any]:
    try:
        if not isinstance(data, dict):
            raise ValueError("ожидается JSON-объект")
        json.dumps(data, allow_nan=False)
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
    except (ValueError, TypeError, SchemaError, ValidationError) as exc:
        # Не включаем ответ модели/схему в ошибку: там могут быть тексты пользователя.
        raise LLMUnavailable("ответ LLM не соответствует JSON Schema") from exc
    return data


def parse_json(text: str, schema: dict[str, Any]) -> dict[str, Any]:
    try:
        data = json.loads(text)
    except (ValueError, TypeError) as exc:
        raise LLMUnavailable("LLM вернула некорректный JSON") from exc
    return validate_data(data, schema)
