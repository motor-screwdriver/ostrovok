"""Агент сбора: план → вызовы MCP к юниту → наблюдения (source/method/evidence из ответа инструмента)."""

import asyncio
import math
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import structlog
from odin_common.catalog import FeatureSpec, ToolHint

from odin_agents.application.ports import McpPort, NewObs, ToolError
from odin_agents.application.text_evidence import observation_origin
from odin_agents.domain.fold import Scalar
from odin_agents.domain.transforms import apply_transform, get_path
from odin_agents.domain.trust import Trust, confidence
from odin_agents.metrics import SOURCE_FAILURES

log = structlog.get_logger()


@dataclass
class Collected:
    observations: list[NewObs] = field(default_factory=list)
    decisions: list[dict[str, Any]] = field(default_factory=list)
    tool_results: list[dict[str, Any]] = field(default_factory=list)
    retryable: list[str] = field(default_factory=list)  # ошибки, которые стоит повторить
    skipped: list[str] = field(default_factory=list)  # ошибки без смысла повторять


def substitute(value: Any, ids: dict[str, str]) -> Any:
    if isinstance(value, str):
        for k, v in ids.items():
            value = value.replace("{" + k + "}", v)
        return value
    if isinstance(value, dict):
        return {k: substitute(v, ids) for k, v in value.items()}
    if isinstance(value, list):
        return [substitute(v, ids) for v in value]
    return value


def _extract_value(step: ToolHint, spec: FeatureSpec, env: dict[str, Any]) -> tuple[Scalar, dict[str, Any]]:
    """→ (значение, доп. evidence). Для text.extract цитата обязательна, иначе ValueError."""
    if step.tool == "text.extract":
        items = get_path(env, "result.items") or []
        item = next((i for i in items if isinstance(i, dict) and i.get("feature_code") == spec.code), None)
        if item is None:
            return None, {}
        quote = str(item.get("quote") or "").strip()
        if not quote:
            raise ValueError("text_extract без цитаты")
        raw = item.get("value")
        return (raw if step.transform is None else apply_transform(step.transform, raw)), {"quote": quote}
    raw = get_path(env, step.value_path)
    return (raw if step.transform is None else apply_transform(step.transform, raw)), {}


def _fill_none(step: ToolHint, value: Scalar, details: dict[str, Any]) -> tuple[Scalar, dict[str, Any]]:
    """Успешный ответ без значения (напр. «в радиусе ничего нет») → if_none из подсказки, если задан."""
    if value is not None or step.if_none is None:
        return value, details
    return step.if_none.value, {**details, **step.if_none.details}


def to_observation(
    step: ToolHint,
    idx: int,
    spec: FeatureSpec,
    env: dict[str, Any],
    *,
    unit_id: str,
    job_key: str,
    trust: Trust,
    now: datetime,
) -> NewObs:
    value, extra = _extract_value(step, spec, env)
    source, method = observation_origin(step.tool, spec.code, value, env, extra)
    details = {k: get_path(env, p) for k, p in step.details_paths.items()}
    value, details = _fill_none(step, value, {k: v for k, v in details.items() if v is not None})
    if spec.code == "parking" and step.tool == "knowledge.hotel_tags":
        value, details = _parking_value(env, value, details)
    _validate_value(spec, value)
    if step.tool == "city.events_near":
        evidence_dates = env.get("evidence") or {}
        details = {**details, "date_from": evidence_dates.get("from"), "date_to": evidence_dates.get("to")}
    evidence = {**_evidence(step, env, extra), "feature_spec_version": spec.version}
    return NewObs(
        unit_id=unit_id,
        feature_code=spec.code,
        value=value,
        details=details,
        source=source,
        source_version=str(env.get("source_version") or "unknown"),
        method=str(method),
        confidence=confidence(trust, source, str(method), now, now, spec.ttl_days),
        observed_at=now,
        idempotency_key=f"{job_key}:{source}:{idx}",
        evidence=evidence,
    )


def _evidence(step: ToolHint, env: dict[str, Any], extra: dict[str, Any]) -> dict[str, Any]:
    return {**(env.get("evidence") or {}), **extra, "tool": step.tool, "value_path": step.value_path}


def _parking_value(env: dict[str, Any], value: Scalar, details: dict[str, Any]) -> tuple[Scalar, dict[str, Any]]:
    if not env.get("evidence", {}).get("identity_verified"):
        value = None
    tags = env.get("result", {}).get("tags", {})
    details.update(
        {
            k: v
            for k, v in {
                "free": {"yes": False, "no": True}.get(tags.get("parking:fee")),
                "private": {"private": True, "public": False}.get(tags.get("parking:ownership")),
            }.items()
            if v is not None
        }
    )
    return value, details


async def run_plan(
    steps: list[ToolHint],
    spec: FeatureSpec,
    mcp: McpPort,
    *,
    unit_id: str,
    hotel_id: str,
    job_key: str,
    trust: Trust,
    now: datetime,
    timeout_s: float,
) -> Collected:
    """Ошибка одного шага не валит остальные. Таймаут всей задачи — TimeoutError (повтор)."""
    out = Collected()
    ids = {"unit_id": unit_id, "hotel_id": hotel_id}
    async with asyncio.timeout(timeout_s):
        for idx, step in enumerate(steps):
            trace: dict[str, Any] = {"tool": step.tool, "args": substitute(step.args, ids)}
            out.tool_results.append(trace)
            try:
                env = await mcp.call(step.tool, trace["args"])
                env = {
                    **env,
                    "evidence": {
                        **(env.get("evidence") or {}),
                        "params": {**trace["args"], **(env.get("evidence") or {}).get("params", {})},
                    },
                }
                trace["response"] = env
                out.observations.append(
                    to_observation(step, idx, spec, env, unit_id=unit_id, job_key=job_key, trust=trust, now=now)
                )
            except ToolError as exc:
                SOURCE_FAILURES.labels(step.tool, exc.category).inc()
                trace["error"] = {"code": exc.code, "message": str(exc)[:300]}
                (out.retryable if exc.retryable else out.skipped).append(f"{step.tool}: {exc}")
                log.warning("tool_error", tool=step.tool, code=exc.code, feature_code=spec.code)
            except ValueError as exc:
                out.skipped.append(f"{step.tool}: {exc}")
    return out


def _validate_value(spec: FeatureSpec, value: Any) -> None:
    if value is None:
        return
    kind = spec.value_schema.type
    allowed = {
        "boolean": isinstance(value, bool),
        "number": isinstance(value, int | float) and not isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "string": isinstance(value, str),
        "enum": value in (spec.value_schema.enum_values or []),
    }
    if not allowed[kind] or (isinstance(value, float) and not math.isfinite(value)):
        raise ValueError("инструмент вернул значение не по схеме признака")
