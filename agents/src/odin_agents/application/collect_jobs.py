"""Задачи collect и verify."""

from datetime import timedelta
from typing import Any

import structlog
from odin_common.catalog import FeatureSpec, ToolHint
from odin_common.feature_value import valid_value
from odin_common.llm.policy import fallback_enabled

from odin_agents.application.claim_verification import verify_claims
from odin_agents.application.collect import Collected, run_plan
from odin_agents.application.context import PRIORITY_COLLECT, Ctx
from odin_agents.application.enrichment import complete_missing
from odin_agents.application.orchestrator import enqueue_collect
from odin_agents.application.plan import make_plan
from odin_agents.application.ports import DeadLetter, Job, Repo, Retry
from odin_agents.domain.fold import Folded, fold
from odin_agents.domain.transforms import value_changed
from odin_agents.metrics import COLLECTION_OUTCOMES, HOTELIER_QUESTIONS, OBSERVATIONS, VERIFY_OUTCOMES

log = structlog.get_logger()


async def ensure_plan(ctx: Ctx, spec: FeatureSpec) -> list[ToolHint]:
    """План кэшируется в features.plan по spec_version: LLM планирует один раз на признак."""
    async with ctx.uow() as repo:
        cached = await repo.get_plan(spec.code, spec.version)
    # Старый кэш не хранит происхождение плана: в строгом режиме не доверяем hints.
    if cached is not None and fallback_enabled():
        return [ToolHint.model_validate(s) for s in cached]
    steps, by = await make_plan(spec, ctx.tools, ctx.llm, ctx.limits.budget())
    async with ctx.uow() as repo:
        await repo.save_plan(spec.code, spec.version, [s.model_dump() for s in steps])
    log.info("plan_cached", feature_code=spec.code, by=by, steps=len(steps))
    return steps


async def enqueue_verify(repo: Repo, unit_id: str, code: str) -> None:
    last = await repo.last_observation_at(unit_id, code)
    await repo.enqueue("verify", {"unit_id": unit_id, "feature_code": code}, f"verify:{unit_id}:{code}:{last}")


async def handle_collect(ctx: Ctx, job: Job) -> dict[str, Any]:
    unit_id, code = job.payload["unit_id"], job.payload["feature_code"]
    async with ctx.uow() as repo:
        spec, unit = await repo.get_spec(code), await repo.get_unit(unit_id)
        if spec is None or unit is None:
            raise DeadLetter(f"нет признака {code} или юнита {unit_id}")
        if spec.composite_of:
            refresh = job.payload.get("refresh", "")  # актуализация пересчитывает составной признак заново
            key = f"composite:{unit_id}:{code}:{await repo.last_observation_at(unit_id, code)}:{refresh}"
            payload = {"unit_id": unit_id, "feature_code": code, **({"refresh": refresh} if refresh else {})}
            await repo.enqueue("composite", payload, key, PRIORITY_COLLECT)
            return {"composite": True}
        name = (await repo.hotel_name(unit.hotel_id) or "") if ctx.adaptive_collection else ""
    steps = await ensure_plan(ctx, spec)
    now = ctx.clock.now()
    got = await run_plan(
        steps,
        spec,
        ctx.mcp,
        unit_id=unit_id,
        hotel_id=unit.hotel_id,
        job_key=job.key,
        trust=ctx.trust,
        now=now,
        timeout_s=ctx.limits.timeout_s,
    )
    if ctx.adaptive_collection:
        got = await complete_missing(ctx, spec, unit, job.key, got, hotel_name=name)
    if got.retryable and not job.last_attempt:  # ничего не пишем: повтор соберёт задачу целиком
        raise Retry("; ".join(got.retryable))
    async with ctx.uow() as repo:  # все наблюдения задачи — одной транзакцией
        written = 0
        for obs in got.observations:
            if await repo.insert_observation(obs):
                written += 1
                OBSERVATIONS.labels(code, obs.method).inc()
        await enqueue_verify(repo, unit_id, code)
    report = _report(got, written)
    COLLECTION_OUTCOMES.labels(report["outcome"]).inc()
    return report


def _hotelier_only(spec: FeatureSpec, folded: Folded) -> bool:
    """Факт даёт только отельер: у признака нет инструментов или последнее значение — его ответ."""
    return spec.ask_hotelier is not None and (not spec.tool_hints or folded.method == "hotelier")


def ask_reason(spec: FeatureSpec, folded: Folded) -> str | None:
    if (
        folded.details.get("verification_status") == "hotelier_attested" or spec.composite_of
    ):  # составной решается через части, не вопросом
        return None
    if folded.status == "stale":  # перепроверить автоматом нечем — переспрашиваем отельера
        return "stale" if _hotelier_only(spec, folded) else None
    if folded.has_conflict:  # конфликт спрашиваем и у признаков без своего вопроса (общий шаблон)
        return "conflict"
    if spec.ask_hotelier is None:
        return None
    if folded.value is None:
        return "missing"
    return "low_confidence" if folded.status == "unknown" else None


async def _after_change(repo: Repo, spec: FeatureSpec, hotel_id: str, marker: str) -> None:
    """Изменилась часть составного признака — пересчитать составной на юните отеля."""
    parents = [s for s in await repo.list_specs() if spec.code in s.composite_of]
    hotel_unit = next((u for u in await repo.hotel_units(hotel_id) if u.level == "hotel"), None)
    if not parents or hotel_unit is None:
        return
    for p in parents:
        key = f"composite:{hotel_unit.id}:{p.code}:{marker}"
        await repo.enqueue("composite", {"unit_id": hotel_unit.id, "feature_code": p.code}, key)


async def handle_verify(ctx: Ctx, job: Job) -> dict[str, Any]:
    unit_id, code = job.payload["unit_id"], job.payload["feature_code"]
    async with ctx.uow() as repo:
        spec, unit = await repo.get_spec(code), await repo.get_unit(unit_id)
        if spec is None or unit is None:
            raise DeadLetter(f"нет признака {code} или юнита {unit_id}")
        claims = await repo.observations(unit_id, code)
    await verify_claims(ctx, spec, unit, claims)
    async with ctx.uow() as repo:  # свёртка, итог, история и последующие задачи — одной транзакцией
        spec, unit = await repo.get_spec(code), await repo.get_unit(unit_id)
        if spec is None or unit is None:
            raise DeadLetter(f"нет признака {code} или юнита {unit_id}")
        observations = [o for o in await repo.observations(unit_id, code) if valid_value(spec, o.value)]
        folded = fold(
            observations,
            tolerance=spec.value_schema.tolerance,
            ttl_days=spec.ttl_days,
            trust=ctx.trust,
            now=ctx.clock.now(),
            spec_version=spec.version,
        )
        folded = _conflict_recheck(ctx, folded) if folded.has_conflict else folded
        prev = await repo.get_value(unit_id, code)
        changed = _changed(prev, folded)
        version = (prev.version if prev else 0) + (1 if changed else 0)
        await repo.save_value(unit_id, code, folded, version, history=changed)
        if not folded.has_conflict:
            await repo.close_conflict_questions(unit_id, code)
        reason = ask_reason(spec, folded)
        if reason and not await repo.has_open_question(unit.hotel_id, code, unit_id):
            payload = {"hotel_id": unit.hotel_id, "feature_code": code, "unit_id": unit_id, "reason": reason}
            again = f":spec{spec.version}:v{version}" if reason == "stale" or spec.version > 1 else ""
            if await repo.enqueue("ask_hotelier", payload, f"ask:{unit.hotel_id}:{code}:{unit_id}:{reason}{again}", 50):
                HOTELIER_QUESTIONS.labels(code, reason).inc()
        if folded.has_conflict and not any(o.method == "hotelier" for o in observations):
            await enqueue_collect(repo, unit_id, spec, f"conflict-v{version}", 25)
        if changed:
            await _after_change(repo, spec, unit.hotel_id, f"{code}@{unit_id}v{version}")
    VERIFY_OUTCOMES.labels(code, folded.status).inc()
    return {"status": folded.status, "value": folded.value, "changed": changed, "version": version, "ask": reason}


def _conflict_recheck(ctx: Ctx, folded: Folded) -> Folded:
    from dataclasses import replace  # noqa: PLC0415

    due = ctx.clock.now() + timedelta(days=1)
    return replace(folded, next_check_at=min(due, folded.next_check_at) if folded.next_check_at else due)


def _report(got: Collected, written: int) -> dict[str, Any]:
    # исход done-задачи: found — есть наблюдение с настоящим значением (null фактом не считается);
    # no_data — источники ответили, значения нет; source_unavailable — инструменты ошибились
    # (в т.ч. на последней попытке). limit_wait и техотказ видны по очереди (queued+run_after / dead).
    if any(o.value is not None for o in got.observations):
        outcome = "found"
    elif got.retryable or got.skipped:
        outcome = "source_unavailable"
    else:
        outcome = "no_data"
    return {
        "outcome": outcome,
        "observations": written,
        "skipped": got.skipped + got.retryable,
        **({"enrichment": got.decisions} if got.decisions else {}),
    }


def _changed(prev: Any, folded: Folded) -> bool:
    return value_changed(None if prev is None else (prev.value, prev.status), folded) or (
        prev is not None and prev.details.get("verification_status") != folded.details.get("verification_status")
    )
