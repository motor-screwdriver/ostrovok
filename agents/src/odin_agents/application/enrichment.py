"""LLM → проверка команды → MCP → результат → LLM; факты пишутся только из ответа инструмента."""

import asyncio
import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

import structlog
from odin_common.catalog import FeatureSpec, ToolHint
from odin_common.llm import LLMRequest, LLMUnavailable
from odin_common.llm.validation import validate_data

from odin_agents.application.collect import Collected, substitute, to_observation
from odin_agents.application.context import Ctx
from odin_agents.application.enrichment_prompt import SYSTEM, decision_schema, prompt
from odin_agents.application.llm_call import Budget, call_json
from odin_agents.application.plan import _parse_llm_plan, validate_step
from odin_agents.application.ports import DeadLetter, ToolError, Unit

log = structlog.get_logger()


@dataclass
class Decision:
    step: ToolHint | None
    observe: bool
    reason: str


def _parse(data: dict[str, Any], spec: FeatureSpec, ctx: Ctx) -> Decision:
    validate_data(data, decision_schema(ctx.tools, spec))
    if data["action"] == "finish":
        return Decision(None, False, data["reason"])
    step = _parse_llm_plan({"steps": [data["step"]]})[0]

    # knowledge.hotel_tags — безопасный инструмент чтения.
    # Если LLM ошиблась только в извлечении значения,
    # разрешаем сначала получить данные без создания observation.
    if data["observe"] and step.tool == "knowledge.hotel_tags":
        extraction_errors = validate_step(step, spec, ctx.tools)
        argument_errors = ctx.tools.validate_args(step.tool, step.args)

        if extraction_errors and not argument_errors:
            return Decision(
                step,
                False,
                data["reason"] + " [read-only: inspect MCP result]",
            )

    errors = validate_step(step, spec, ctx.tools) if data["observe"] else ctx.tools.validate_args(step.tool, step.args)
    if data["observe"] and step.tool == "text.fetch_hotel_text":
        errors.append("сырую страницу нельзя сохранять как значение признака")
    if errors:
        raise ValueError("; ".join(errors))
    return Decision(step, data["observe"], data["reason"])


async def _decide(
    ctx: Ctx, spec: FeatureSpec, unit: Unit, history: list[dict[str, Any]], budget: Budget, *, hotel_name: str
) -> Decision | None:
    req = LLMRequest(
        "enrich_step",
        "smart",
        SYSTEM,
        prompt(
            spec,
            unit.id,
            unit.hotel_id,
            history,
            ctx.tools,
            target={"hotel": hotel_name, "unit": unit.label, "level": unit.level},
        ),
        decision_schema(ctx.tools, spec),
        max_tokens=600,
    )
    return await asyncio.wait_for(
        call_json(ctx.llm, req, lambda d: _parse(d, spec, ctx), budget), min(10.0, budget.remaining_s())
    )


def _args(step: ToolHint, unit: Unit, history: list[dict[str, Any]], code: str) -> dict[str, Any]:
    args: dict[str, Any] = substitute(step.args, {"unit_id": unit.id, "hotel_id": unit.hotel_id})
    if args.get("unit_id", unit.id) != unit.id or args.get("hotel_id", unit.hotel_id) != unit.hotel_id:
        raise ValueError("нельзя менять целевой отель или юнит")
    if step.tool == "text.extract":
        if args.get("feature_codes") != [code]:
            raise ValueError("text.extract должен проверять только текущий признак")
        if "text" in args:
            fetched = [r.get("response", {}).get("result", {}) for r in history if r["tool"] == "text.fetch_hotel_text"]
            page = next((p for p in fetched if p.get("text") == args["text"] and p.get("url")), None)
            if page is None:
                raise ValueError("текст должен быть получен инструментом, а не придуман LLM")
            # Повторное чтение через source_cache сохраняет настоящую URL-атрибуцию и проверку цитаты.
            url = urlsplit(page["url"])
            args.pop("text")
            args["path"] = url.path + ("?" + url.query if url.query else "")
    return args


async def complete_missing(
    ctx: Ctx, spec: FeatureSpec, unit: Unit, job_key: str, got: Collected, *, hotel_name: str = ""
) -> Collected:
    budget = ctx.limits.budget()
    seen = {_key(r["tool"], r["args"]) for r in got.tool_results}
    for _ in range(max(0, ctx.enrichment_turns)):
        if (
            any(o.value is not None for o in got.observations)
            or len(seen) >= budget.max_steps
            or budget.remaining_s() <= 0
        ):
            break
        try:
            decision = await _decide(ctx, spec, unit, got.tool_results, budget, hotel_name=hotel_name)
        except (LLMUnavailable, DeadLetter, TimeoutError) as exc:
            got.decisions.append({"action": "stop", "reason": str(exc)[:200]})
            break  # квота/схема: остаётся штатная проверка и вопрос отельеру, а не догадка
        if decision is not None:
            got.decisions.append(
                {
                    "tool": decision.step.tool if decision.step else None,
                    "observe": decision.observe,
                    "reason": decision.reason[:200],
                }
            )
        if decision is None or decision.step is None:
            break
        await _execute(ctx, spec, unit, job_key, decision, got=got, seen=seen, budget=budget)
    return got


async def _execute(
    ctx: Ctx,
    spec: FeatureSpec,
    unit: Unit,
    job_key: str,
    decision: Decision,
    *,
    got: Collected,
    seen: set[str],
    budget: Budget,
) -> None:
    step = decision.step
    assert step is not None
    trace: dict[str, Any] = {"tool": step.tool, "args": step.args}
    try:
        args = _args(step, unit, got.tool_results, spec.code)
        trace["args"] = args
        key = _key(step.tool, args)
        if key in seen:
            raise ValueError("этот вызов уже выполнен")
        errors = ctx.tools.validate_args(step.tool, args)
        if errors:
            raise ValueError("; ".join(errors))
        seen.add(key)
        env = await asyncio.wait_for(ctx.mcp.call(step.tool, args), budget.remaining_s())
        trace["response"] = env
        if decision.observe:
            _observe(ctx, spec, unit, step, got, job_key=job_key, env=env)
        log.info("enrichment_tool", tool=step.tool, feature_code=spec.code, observe=decision.observe)
    except (ToolError, ValueError, TimeoutError) as exc:
        trace["error"] = str(exc)[:300]
        # Не потерять политику повторов существующего конвейера.
        (got.retryable if isinstance(exc, ToolError) and exc.retryable else got.skipped).append(f"{step.tool}: {exc}")
    got.tool_results.append(trace)


def _key(tool: str, args: dict[str, Any]) -> str:
    return tool + json.dumps(args, sort_keys=True, ensure_ascii=False)


def _observe(
    ctx: Ctx, spec: FeatureSpec, unit: Unit, step: ToolHint, got: Collected, *, job_key: str, env: dict[str, Any]
) -> None:
    observation = to_observation(
        step,
        len(got.tool_results),
        spec,
        env,
        unit_id=unit.id,
        job_key=job_key,
        trust=ctx.trust,
        now=ctx.clock.now(),
    )

    # Нет подтверждённого значения — нет observation.
    # False и 0 являются допустимыми значениями.
    if observation.value is None:
        log.info(
            "enrichment_no_fact",
            tool=step.tool,
            feature_code=spec.code,
        )
        return

    got.observations.append(observation)
