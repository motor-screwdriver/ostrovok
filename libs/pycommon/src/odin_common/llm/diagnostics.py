"""Bounded validation diagnostics: never log model responses, inputs or credentials."""

import re
from typing import Any

from jsonschema.exceptions import ValidationError as SchemaValidationError
from pydantic import ValidationError

_SECRET = re.compile(
    r"AIza[\w-]+|gsk_[\w-]+|sk-[\w-]+|Bearer\s+\S+|(?i:api[_-]?key|token|password|secret)\s*[=:]\s*\S+"
)


def safe_error(text: str, limit: int = 400) -> str:
    return _SECRET.sub("[redacted]", text)[:limit]


def validation_diagnostic(exc: Exception) -> dict[str, Any]:
    cause: BaseException | None = exc
    while cause is not None:
        if isinstance(cause, ValidationError):
            issues = [
                {
                    "path": safe_error(".".join(map(str, e["loc"])), 100),
                    "code": e["type"],
                    "message": safe_error(e["msg"], 180),
                }
                for e in cause.errors(include_input=False, include_context=False, include_url=False)[:5]
            ]
            return {"stage": "pydantic", "issues": issues}
        if isinstance(cause, SchemaValidationError):
            return {
                "stage": "json_schema",
                "path": safe_error(".".join(map(str, cause.absolute_path)), 100),
                "validator": cause.validator,
            }
        if type(cause).__name__ == "JSONDecodeError":
            return {"stage": "json", "message": "Некорректный JSON"}
        cause = cause.__cause__
    return {"stage": "semantic" if isinstance(exc, ValueError) else "api", "message": safe_error(str(exc))}
