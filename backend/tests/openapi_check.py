"""Проверка ответов по contracts/openapi.yaml (OpenAPI 3.0 → JSON Schema 2020-12 на лету)."""

import copy
from functools import cache
from pathlib import Path
from typing import Any

import httpx
import yaml
from jsonschema import Draft202012Validator, FormatChecker

SPEC_PATH = Path(__file__).resolve().parents[2] / "contracts" / "openapi.yaml"


@cache
def spec() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    return data


def to_json_schema(node: Any) -> Any:
    if isinstance(node, list):
        return [to_json_schema(n) for n in node]
    if not isinstance(node, dict):
        return node
    out = {k: to_json_schema(v) if k not in ("example", "examples") else v for k, v in node.items()}
    if out.pop("nullable", False):
        return {"anyOf": [out, {"type": "null"}]}
    return out


@cache
def components() -> dict[str, Any]:
    return to_json_schema(copy.deepcopy(spec()["components"]))  # type: ignore[no-any-return]


def _resolve(ref_or_obj: dict[str, Any]) -> dict[str, Any]:
    ref = ref_or_obj.get("$ref")
    if not ref:
        return ref_or_obj
    node: Any = spec()
    for part in ref.lstrip("#/").split("/"):
        node = node[part]
    return node  # type: ignore[no-any-return]


def response_schema(method: str, template: str, status: int) -> dict[str, Any]:
    operation = spec()["paths"][template][method.lower()]
    responses = operation["responses"]
    assert str(status) in responses, f"{method} {template}: статус {status} не описан в контракте ({list(responses)})"
    content = _resolve(responses[str(status)]).get("content", {})
    return content["application/json"]["schema"]  # type: ignore[no-any-return]


def validate(response: httpx.Response, method: str, template: str) -> None:
    assert response.headers["content-type"].startswith("application/json"), response.text[:200]
    schema = to_json_schema(response_schema(method, template, response.status_code))
    wrapper = {"components": components(), **({"$ref": schema["$ref"]} if "$ref" in schema else schema)}
    errors = sorted(
        Draft202012Validator(wrapper, format_checker=FormatChecker()).iter_errors(response.json()),
        key=lambda e: list(e.path),
    )
    assert not errors, f"{method} {template} -> {response.status_code}: " + "; ".join(
        f"{'/'.join(map(str, e.path))}: {e.message[:200]}" for e in errors[:5]
    )
