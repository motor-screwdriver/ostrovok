"""План сбора признака: LLM планирует один раз на spec_version, иначе — tool_hints спецификации."""

import json
from typing import Any

import structlog
from odin_common.catalog import FeatureSpec, ToolHint
from odin_common.llm import LLMPort, LLMRequest

from odin_agents.application.llm_call import Budget, call_json
from odin_agents.application.ports import DeadLetter
from odin_agents.application.toolcat import VALUE_TYPES, ToolCatalog
from odin_agents.domain.transforms import is_known_transform

log = structlog.get_logger()
SYSTEM = (
    "Ты планировщик сбора признака отеля. Факты считают только инструменты; ничего не угадывай. "
    "Выбери 1–4 вызова инструментов из списка, которые дают значение признака. args — JSON-объект "
    'аргументов строго по входной схеме, вместо id юнита пиши "{unit_id}". value_path — путь к скаляру '
    "в ответе, начинается с result. transform — null или одно из: osm_yesno, num (число из строки), "
    "mean (среднее списка), not, lte:N, gte:N, eq:X."
)


def plan_schema(tools: list[str]) -> dict[str, Any]:
    step = {
        "type": "object",
        "additionalProperties": False,
        "required": ["tool", "args_json", "value_path", "transform", "details_paths_json"],
        "properties": {
            "tool": {"type": "string", "enum": tools},
            "args_json": {"type": "string"},
            "value_path": {"type": "string"},
            "transform": {"type": ["string", "null"]},
            "details_paths_json": {"type": "string"},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["steps"],
        "properties": {"steps": {"type": "array", "items": step}},
    }


def _value_type_ok(spec: FeatureSpec, out_types: list[str], transform: str | None) -> bool:
    produced = set(out_types) if transform is None else {"number"} if transform in ("num", "mean") else {"boolean"}
    if "any" in produced:
        return True
    want = VALUE_TYPES.get(spec.value_schema.type, {"string"})
    return bool(want & produced)


def validate_step(step: ToolHint, spec: FeatureSpec, catalog: ToolCatalog) -> list[str]:
    errs = catalog.validate_args(step.tool, step.args)
    if errs:
        return errs
    if step.tool == "text.extract":
        return []  # значение и цитата берутся из items по коду признака
    if step.transform is not None and not is_known_transform(step.transform):
        return [f"{step.tool}: неизвестный transform {step.transform}"]
    out = catalog.output_type(step.tool, step.value_path)
    if out is None:
        return [f"{step.tool}: в ответе нет поля {step.value_path}"]
    if not _value_type_ok(spec, out, step.transform):
        return [f"{step.tool}: {step.value_path} ({'|'.join(out)}) не даёт тип {spec.value_schema.type}"]
    return []


def validate_plan(steps: list[ToolHint], spec: FeatureSpec, catalog: ToolCatalog, max_steps: int) -> list[str]:
    if not steps:
        return ["план пуст"]
    if len(steps) > max_steps:
        return [f"шагов {len(steps)} > лимита {max_steps}"]
    return [e for s in steps for e in validate_step(s, spec, catalog)]


def _parse_llm_plan(data: dict[str, Any]) -> list[ToolHint]:
    steps = []
    for raw in data["steps"]:
        steps.append(
            ToolHint(
                tool=raw["tool"],
                args=json.loads(raw["args_json"] or "{}"),
                value_path=raw["value_path"],
                transform=raw.get("transform") or None,
                details_paths=json.loads(raw.get("details_paths_json") or "{}"),
            )
        )
    return steps


def _carry_if_none(steps: list[ToolHint], spec: FeatureSpec) -> list[ToolHint]:
    """План от LLM не знает про if_none — берём его из подсказки каталога с тем же инструментом."""
    donors = {h.tool: h.if_none for h in spec.tool_hints if h.if_none is not None}
    return [s if s.if_none or s.tool not in donors else s.model_copy(update={"if_none": donors[s.tool]}) for s in steps]


async def make_plan(
    spec: FeatureSpec, catalog: ToolCatalog, llm: LLMPort, budget: Budget
) -> tuple[list[ToolHint], str]:
    """→ (шаги, откуда: llm | hints | ask_only). LLM не дала валидный план → hints; нет подсказок → DeadLetter."""
    if not spec.tool_hints and spec.ask_hotelier is not None:
        return [], "ask_only"  # признак знает только отельер

    def parse(data: dict[str, Any]) -> list[ToolHint]:
        steps = _parse_llm_plan(data)
        errs = validate_plan(steps, spec, catalog, budget.max_steps)
        if errs:
            raise ValueError("; ".join(errs))
        return steps

    hints = json.dumps([h.model_dump(exclude_none=True) for h in spec.tool_hints], ensure_ascii=False)
    req = LLMRequest(
        purpose="plan",
        tier="smart",
        system=SYSTEM,
        user=f"Признак {spec.code}: {spec.description_ru}\nТип значения: {spec.value_schema.type}, "
        f"уровень: {spec.level}.\nПодсказки: {hints}\nИнструменты:\n{catalog.describe()}",
        schema=plan_schema(sorted(catalog.tools)),
        replay_key=f"{spec.code}:v{spec.version}",
    )
    try:
        steps = await call_json(llm, req, parse, budget)
    except DeadLetter as exc:  # LLM не справилась — подсказки каталога годятся как фолбэк
        if not spec.tool_hints:
            raise
        log.warning("plan_llm_failed_use_hints", feature_code=spec.code, error=str(exc)[:200])
        return list(spec.tool_hints)[: budget.max_steps], "hints"
    if steps is not None:
        return _carry_if_none(steps, spec), "llm"
    return list(spec.tool_hints)[: budget.max_steps], "hints"
