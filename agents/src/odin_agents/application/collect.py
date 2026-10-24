"""Агент сбора: план → вызовы MCP к юниту → наблюдения (source/method/evidence из ответа инструмента)."""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import structlog
from odin_common.catalog import FeatureSpec, ToolHint

from odin_agents.application.ports import McpPort, NewObs, ToolError
from odin_agents.domain.fold import Scalar
from odin_agents.domain.transforms import apply_transform, get_path
from odin_agents.domain.trust import METHODS, Trust, confidence

log = structlog.get_logger()


@dataclass
class Collected:
    observations: list[NewObs] = field(default_factory=list)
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
        return apply_transform(step.transform, item.get("value")), {"quote": quote}
    return apply_transform(step.transform, get_path(env, step.value_path)), {}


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
    source = str(env.get("source") or step.tool.split(".")[0])
    method = env.get("method") if env.get("method") in METHODS else "geo_compute"
    details = {k: get_path(env, p) for k, p in step.details_paths.items()}
    value, details = _fill_none(step, value, {k: v for k, v in details.items() if v is not None})
    evidence = {**(env.get("evidence") or {}), **extra, "tool": step.tool, "value_path": step.value_path}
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
            try:
                env = await mcp.call(step.tool, substitute(step.args, ids))
                out.observations.append(
                    to_observation(step, idx, spec, env, unit_id=unit_id, job_key=job_key, trust=trust, now=now)
                )
            except ToolError as exc:
                (out.retryable if exc.retryable else out.skipped).append(f"{step.tool}: {exc}")
                log.warning("tool_error", tool=step.tool, code=exc.code, feature_code=spec.code)
            except ValueError as exc:
                out.skipped.append(f"{step.tool}: {exc}")
    return out
