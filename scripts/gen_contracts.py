"""Генерация производных контрактов.

1. FeatureSpec из pydantic-модели (odin_common.catalog) -> хвост contracts/openapi.yaml (OpenAPI 3.0, nullable)
   и contracts/schemas/FeatureSpec.json (JSON Schema 2020-12).
2. Остальные components/schemas -> contracts/schemas/<Name>.json (самодостаточные, $defs).

Запуск: `make contracts` (из корня). `--check` — только проверить, что файлы актуальны (контрактный тест).
"""

import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml
from odin_common.catalog import FeatureSpec

ROOT = Path(__file__).resolve().parents[1]
OPENAPI = ROOT / "contracts" / "openapi.yaml"
SCHEMAS = ROOT / "contracts" / "schemas"
MARKER = "    FeatureSpec:\n"


def _inline(node: Any, defs: dict[str, Any]) -> Any:
    if isinstance(node, dict):
        if "$ref" in node:
            return _inline(defs[node["$ref"].split("/")[-1]], defs)
        return {k: _inline(v, defs) for k, v in node.items() if k != "title"}
    if isinstance(node, list):
        return [_inline(v, defs) for v in node]
    return node


def _to_openapi30(node: Any) -> Any:
    """anyOf [X, {type: null}] -> X + nullable; const -> enum."""
    if isinstance(node, list):
        return [_to_openapi30(v) for v in node]
    if not isinstance(node, dict):
        return node
    any_of = node.get("anyOf")
    if any_of and {"type": "null"} in any_of:
        rest = [s for s in any_of if s != {"type": "null"}]
        node = {k: v for k, v in node.items() if k != "anyOf"}
        node = {**(rest[0] if len(rest) == 1 else {"anyOf": rest}), **node, "nullable": True}
    return {k: _to_openapi30(v) for k, v in node.items()}


def feature_spec_schema() -> dict[str, Any]:
    return FeatureSpec.model_json_schema()


def openapi_text() -> str:
    raw = feature_spec_schema()
    inlined = _inline({k: v for k, v in raw.items() if k != "$defs"}, raw.get("$defs", {}))
    block = yaml.safe_dump(_to_openapi30(inlined), allow_unicode=True, sort_keys=False, width=120)
    body = "".join(f"      {line}\n" for line in block.splitlines())
    head = OPENAPI.read_text(encoding="utf-8").split(MARKER)[0]
    return head + MARKER + body


def _nullable_to_jsonschema(node: Any) -> Any:
    if isinstance(node, list):
        return [_nullable_to_jsonschema(v) for v in node]
    if not isinstance(node, dict):
        return node
    node = {k: _nullable_to_jsonschema(v) for k, v in node.items() if k not in ("example",)}
    if node.pop("nullable", False):
        if "type" in node and isinstance(node["type"], str):
            node["type"] = [node["type"], "null"]
            if "enum" in node and None not in node["enum"]:
                node["enum"] = [*node["enum"], None]
        elif "$ref" in node or "allOf" in node:
            inner = {k: node.pop(k) for k in ("$ref", "allOf") if k in node}
            node["anyOf"] = [inner, {"type": "null"}]
    return node


def _reachable(node: Any, defs: dict[str, Any], seen: set[str] | None = None) -> set[str]:
    seen = set() if seen is None else seen
    for ref in re.findall(r'"#/\$defs/(\w+)"', json.dumps(node)):
        if ref not in seen:
            seen.add(ref)
            _reachable(defs[ref], defs, seen)
    return seen


def component_files(openapi: dict[str, Any]) -> dict[str, str]:
    comps = openapi["components"]["schemas"]
    defs = {
        k: json.loads(json.dumps(_nullable_to_jsonschema(v)).replace("#/components/schemas/", "#/$defs/"))
        for k, v in comps.items()
    }
    out = {}
    for name, schema in defs.items():
        doc = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": f"{name}.json", **copy.deepcopy(schema)}
        if name == "FeatureSpec":
            doc = {"$schema": doc["$schema"], "$id": doc["$id"], **feature_spec_schema()}
        else:
            doc["$defs"] = {k: defs[k] for k in sorted(_reachable(schema, defs)) if k != name}
        out[f"{name}.json"] = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    return out


def main(check: bool) -> int:
    text = openapi_text()
    files = {OPENAPI: text} | {SCHEMAS / n: c for n, c in component_files(yaml.safe_load(text)).items()}
    stale = [p for p, c in files.items() if not p.exists() or p.read_text(encoding="utf-8") != c]
    if check:
        for p in stale:
            print(f"устарел: {p.relative_to(ROOT)} — запустите make contracts")
        return 1 if stale else 0
    SCHEMAS.mkdir(parents=True, exist_ok=True)
    for p in stale:
        p.write_text(files[p], encoding="utf-8")
        print(f"обновлён: {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
