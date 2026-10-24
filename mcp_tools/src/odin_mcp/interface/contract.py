"""Чтение contracts/mcp-tools.yaml: список серверов/инструментов и их JSON Schema (без $ref на definitions)."""

import copy
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

_Json = dict[str, Any]


def contract_path() -> Path:
    env = os.environ.get("CONTRACTS_DIR")
    if env:
        return Path(env) / "mcp-tools.yaml"
    for base in Path(__file__).resolve().parents:
        if (base / "contracts" / "mcp-tools.yaml").exists():
            return base / "contracts" / "mcp-tools.yaml"
    return Path("../contracts/mcp-tools.yaml")


def _inline(node: Any, defs: _Json) -> Any:
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref in defs:
            return _inline(copy.deepcopy(defs[ref]), defs)
        return {k: _inline(v, defs) for k, v in node.items()}
    if isinstance(node, list):
        return [_inline(v, defs) for v in node]
    return node


def _object_schema(spec: _Json, defs: _Json) -> _Json:
    schema = {"type": "object", **spec}
    schema.setdefault("properties", {})
    return _inline(schema, defs)  # type: ignore[no-any-return]


@lru_cache(maxsize=1)
def load_contract() -> _Json:
    """{'envelope': schema, 'servers': {server: {tool: {description, method, input, output}}}}."""
    raw = yaml.safe_load(contract_path().read_text(encoding="utf-8"))
    defs = raw.get("definitions", {})
    servers: _Json = {}
    for sname, server in raw["servers"].items():
        servers[sname] = {
            "description": server.get("description", ""),
            "tools": {
                tname: {
                    "description": " ".join(str(tool.get("description", "")).split()),
                    "method": tool["method"],
                    "input": _object_schema(tool["input"], defs),
                    "output": _object_schema(tool["output"], defs),
                }
                for tname, tool in server["tools"].items()
            },
        }
    return {"envelope": raw["envelope"], "servers": servers}
