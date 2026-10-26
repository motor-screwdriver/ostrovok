"""Агент отельера: текст вопроса и разбор ответа (LLM со строгой схемой, фолбэк — правила)."""

import json
import re
from collections import defaultdict
from typing import Any

from odin_common.catalog import AskHotelier, FeatureSpec
from odin_common.feature_value import valid_value
from odin_common.llm import LLMPort, LLMRequest, LLMUnavailable, normalize_text
from odin_common.llm.validation import validate_data

from odin_agents.application.answer_rules import parse_answer
from odin_agents.application.llm_call import Budget, call_json
from odin_agents.application.prompts import HOTELIER_PARSER

_JSON_TYPES = {"boolean": "boolean", "number": "number", "integer": "integer", "string": "string"}
DEFAULT_ASK = {"boolean": "boolean", "number": "number", "integer": "integer"}


def fmt_value(v: Any) -> str:
    if v is True:
        return "да"
    if v is False:
        return "нет"
    return "нет данных" if v is None else str(v)


def template_question(ask: AskHotelier, unit_label: str, conflict: dict[str, Any] | None) -> str:
    text = ask.template_ru.format_map(defaultdict(str, unit_label=unit_label))
    if conflict and conflict.get("values"):
        parts = [f"{v['source']} — {fmt_value(v.get('value'))}" for v in conflict["values"]]
        text += " По нашим данным источники расходятся: " + "; ".join(parts) + "."
    return text


def generic_conflict_question(spec: FeatureSpec, unit_label: str, conflict: dict[str, Any] | None) -> str:
    """Общий шаблон для признака без своего вопроса: «Источники расходятся: … Как на самом деле — …?»"""
    unit = f" {spec.value_schema.unit}" if spec.value_schema.unit else ""
    vals = (conflict or {}).get("values") or []
    parts = (
        "; ".join(f"{v['source']} — {fmt_value(v.get('value'))}{unit}" for v in vals) or "нет согласованного значения"
    )
    where = "" if unit_label == "отель" else f" ({unit_label})"
    return f"Источники расходятся: {parts}. Как на самом деле — {spec.title_ru.lower()}{where}?"


async def compose_question(
    llm: LLMPort,
    spec: FeatureSpec,
    unit_label: str,
    conflict: dict[str, Any] | None,
    budget: Budget,
    *,
    rephrase: bool = True,
) -> tuple[str, str]:
    """→ (вопрос, кто сформулировал: llm | template)."""
    if spec.ask_hotelier is None:  # общий шаблон без LLM
        return generic_conflict_question(spec, unit_label, conflict), "template"
    base = template_question(spec.ask_hotelier, unit_label, conflict)
    if not rephrase:
        return base, "template"

    def parse(data: dict[str, Any]) -> str:
        q = str(data["question"]).strip()
        if not 10 <= len(q) <= 600:
            raise ValueError("вопрос должен быть от 10 до 600 символов")
        return q

    req = LLMRequest(
        purpose="hotelier_question",
        tier="fast",
        system="Переформулируй вопрос отельеру вежливо и коротко, по-русски, не добавляя новых фактов.",
        user=base,
        schema={
            "type": "object",
            "additionalProperties": False,
            "required": ["question"],
            "properties": {"question": {"type": "string"}},
        },
    )
    q = await call_json(llm, req, parse, budget)
    return (q, "llm") if q else (base, "template")


def ask_fields(spec: FeatureSpec) -> tuple[dict[str, str], str]:
    if spec.ask_hotelier is not None:
        fields = dict(spec.ask_hotelier.fields)
        name = spec.ask_hotelier.value_field
        fields[name] = DEFAULT_ASK.get(spec.value_schema.type, "string")
        return fields, name
    return {"value": DEFAULT_ASK.get(spec.value_schema.type, "string")}, "value"


def _field_schema(kind: str) -> dict[str, Any]:
    if kind.startswith("list"):
        return {"type": ["array", "null"], "items": {"type": "string"}}
    return {"type": [_JSON_TYPES.get(kind, "string"), "null"]}


def parse_schema(fields: dict[str, str]) -> dict[str, Any]:
    fprops = {k: _field_schema(v) for k, v in fields.items()}
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["understood", "fields", "note"],
        "properties": {
            "understood": {"type": "boolean"},
            "note": {"type": "string"},
            "fields": {"type": "object", "additionalProperties": False, "required": list(fields), "properties": fprops},
        },
    }


def _check_llm_parse(data: dict[str, Any], fields: dict[str, str], value_field: str) -> dict[str, Any]:
    got = data["fields"]
    if set(got) != set(fields):
        raise ValueError(f"поля должны быть ровно {sorted(fields)}")
    value = got.get(value_field) if data["understood"] else None
    if fields[value_field] == "boolean" and value is not None and not isinstance(value, bool):
        raise ValueError(f"{value_field} должно быть boolean")
    details = {k: v for k, v in got.items() if k != value_field and v is not None}
    return {"understood": value is not None, "value": value, "details": details, "fields": got, "note": data["note"]}


async def parse_reply(llm: LLMPort, spec: FeatureSpec, question: str, text: str, budget: Budget) -> dict[str, Any]:
    """→ parsed {understood, value, details, fields, note, parser}."""
    fields, value_field = ask_fields(spec)
    if re.search(r"возможн|вероятн|наверное|может быть|не уверен", text.lower()):
        return {**parse_answer(text, fields, value_field), "understood": False, "value": None, "parser": "rules"}
    structured = _structured_reply(text, fields, value_field)
    if structured is not None:
        return _fit_value(spec, structured)
    req = LLMRequest(
        purpose="hotelier_parse",
        tier="fast",
        system=HOTELIER_PARSER,
        user=f"Признак: {spec.title_ru}\nВопрос: {question}\nОтвет: {text}",
        schema=parse_schema(fields),
        replay_key=f"{spec.code}\n{text}",
    )
    parsed = await call_json(llm, req, lambda d: _check_llm_parse(d, fields, value_field), budget)
    out = (
        {**parsed, "parser": "llm"}
        if parsed is not None
        else {**parse_answer(text, fields, value_field, [spec.title_ru, *spec.query.synonyms_ru]), "parser": "rules"}
    )
    return _fit_value(spec, out)


def _fit_value(spec: FeatureSpec, parsed: dict[str, Any]) -> dict[str, Any]:
    parsed = _fit_enum(spec, parsed)
    if not valid_value(spec, parsed["value"]):
        return {**parsed, "understood": False, "value": None, "details": {}, "note": "ответ не по схеме признака"}
    return parsed


def match_enum(text: str, values: list[str]) -> str | None:
    """Значение enum, названное в ответе (подчёркивания = пробелы, регистр и знаки не важны); не ровно одно — None."""
    plain = re.sub(r"[^\w\s]", " ", normalize_text(text).replace("_", " "))
    norm = f" {plain} "
    found = {v for v in values if f" {v.lower().replace('_', ' ')} " in norm}
    return found.pop() if len(found) == 1 else None


def _fit_enum(spec: FeatureSpec, parsed: dict[str, Any]) -> dict[str, Any]:
    """Общий вопрос: значение enum должно быть из допустимых, иначе ответ не понят."""
    values = spec.value_schema.enum_values
    if spec.value_schema.type != "enum" or not values:
        return parsed
    chosen = match_enum(str(parsed.get("value") or ""), values)
    if chosen is None:
        return {**parsed, "understood": False, "value": None, "details": {}, "note": "значение не из списка допустимых"}
    return {**parsed, "understood": True, "value": chosen, "note": ""}


def _structured_reply(text: str, fields: dict[str, str], value_field: str) -> dict[str, Any] | None:
    try:
        raw = json.loads(text)
    except ValueError:
        return None
    if not isinstance(raw, dict) or "hotelier_fields" not in raw:
        return None
    data = {"understood": True, "fields": raw["hotelier_fields"], "note": "Ответ из формы"}
    try:
        validate_data(data, parse_schema(fields))
        return {**_check_llm_parse(data, fields, value_field), "parser": "rules"}
    except (LLMUnavailable, ValueError, KeyError, TypeError):
        return {
            "understood": False,
            "value": None,
            "fields": {},
            "details": {},
            "note": "Проверьте типы и заполнение полей формы",
            "parser": "rules",
        }
