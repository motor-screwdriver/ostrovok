"""Каталог MCP-инструментов (contracts/mcp-tools.yaml): проверка аргументов и value_path без jsonschema.

# ponytail: поддержано подмножество JSON Schema, которое реально встречается в каталоге
# (type, enum, required, properties, minimum/maximum, items, $ref на definitions). Понадобится больше —
# подключить jsonschema и развернуть $ref.
"""

import re
from dataclasses import dataclass
from typing import Any

PLACEHOLDER = re.compile(r"^\{(unit_id|hotel_id)\}$")
_PY_TYPES: dict[str, tuple[type, ...]] = {
    "string": (str,),
    "number": (int, float),
    "integer": (int,),
    "boolean": (bool,),
    "array": (list,),
    "object": (dict,),
    "null": (type(None),),
}
VALUE_TYPES = {"boolean": {"boolean"}, "number": {"number", "integer"}, "integer": {"integer", "number"}}


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    method: str
    input: dict[str, Any]
    output: dict[str, Any]


class ToolCatalog:
    def __init__(self, raw: dict[str, Any]) -> None:
        self.definitions: dict[str, Any] = raw.get("definitions", {})
        self.tools: dict[str, Tool] = {}
        for server, sdef in raw.get("servers", {}).items():
            for tname, t in sdef.get("tools", {}).items():
                name = f"{server}.{tname}"
                self.tools[name] = Tool(name, t.get("description", ""), t["method"], t["input"], t["output"])

    def _resolve(self, schema: dict[str, Any]) -> dict[str, Any]:
        ref = schema.get("$ref")
        return dict(self.definitions.get(ref, {})) if ref else schema

    def _check(self, value: Any, schema: dict[str, Any], where: str) -> list[str]:
        schema = self._resolve(schema)
        if isinstance(value, str) and PLACEHOLDER.match(value):
            return []
        types = schema.get("type")
        allowed = [types] if isinstance(types, str) else (types or [])
        if allowed and not _type_ok(value, allowed):
            return [f"{where}: ожидается {'|'.join(allowed)}, получено {type(value).__name__}"]
        errs = []
        if "enum" in schema and value not in schema["enum"]:
            errs.append(f"{where}: {value!r} не из {schema['enum']}")
        if isinstance(value, int | float) and not isinstance(value, bool):
            if "minimum" in schema and value < schema["minimum"]:
                errs.append(f"{where}: меньше {schema['minimum']}")
            if "maximum" in schema and value > schema["maximum"]:
                errs.append(f"{where}: больше {schema['maximum']}")
        if isinstance(value, dict) and "properties" in schema:
            errs += self._check_object(value, schema, where)
        if isinstance(value, list) and "items" in schema:
            for i, item in enumerate(value):
                errs += self._check(item, schema["items"], f"{where}[{i}]")
        return errs

    def _check_object(self, value: dict[str, Any], schema: dict[str, Any], where: str) -> list[str]:
        props = schema.get("properties", {})
        errs = [f"{where}.{k}: обязательный аргумент" for k in schema.get("required", []) if k not in value]
        for k, v in value.items():
            if k not in props:
                errs.append(f"{where}.{k}: нет такого аргумента")
            else:
                errs += self._check(v, props[k], f"{where}.{k}")
        return errs

    def validate_args(self, tool: str, args: dict[str, Any]) -> list[str]:
        if tool not in self.tools:
            return [f"инструмента {tool} нет в contracts/mcp-tools.yaml"]
        return self._check_object(args, self.tools[tool].input, tool)

    def output_type(self, tool: str, value_path: str) -> list[str] | None:
        """Тип поля ответа по value_path («result.x...»); None — пути нет. Вложенное в object — ["any"]."""
        parts = value_path.split(".")
        if tool not in self.tools or len(parts) < 2 or parts[0] != "result":
            return None
        prop = self.tools[tool].output.get("properties", {}).get(parts[1])
        if prop is None:
            return None
        prop = self._resolve(prop)
        types = prop.get("type", "object")
        types = [types] if isinstance(types, str) else list(types)
        if len(parts) > 2:
            # вглубь объекта и массива («months.*.temp_c»)
            return ["any"] if "object" in types or "array" in types else None
        return types

    def describe(self, *, include_output: bool = False) -> str:
        return "\n".join(
            f"- {t.name} [{t.method}]: {t.description.strip()} вход: {t.input}"
            + (
                " выход: "
                + ", ".join(
                    f"result.{name}: {self._resolve(prop).get('type', 'object')}"
                    for name, prop in t.output.get("properties", {}).items()
                )
                if include_output
                else ""
            )
            for t in self.tools.values()
        )


def _type_ok(value: Any, allowed: list[str]) -> bool:
    for t in allowed:
        py = _PY_TYPES.get(t, (object,))
        if isinstance(value, bool) and t not in ("boolean",):
            continue
        if isinstance(value, py):
            return True
    return False
