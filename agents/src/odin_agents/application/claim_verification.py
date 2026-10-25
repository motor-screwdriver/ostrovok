"""Independent checks inside verify. No LLM, fan-out, new agent or new persistence."""

import re
from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

from odin_common.catalog import FeatureSpec, ToolHint

from odin_agents.application.collect import run_plan
from odin_agents.application.context import Ctx
from odin_agents.application.ports import Unit
from odin_agents.domain.claim_check import decision
from odin_agents.domain.fold import Obs, latest_per_source
from odin_agents.domain.trust import age_days, freshness, is_expired
from odin_agents.metrics import INDEPENDENT_CHECKS

PARKING_KEYS = ["parking", "parking:fee", "parking:access", "parking:ownership"]


def claim_of(obs: Obs, spec: FeatureSpec) -> dict[str, Any]:
    text = str(obs.evidence.get("quote") or "").lower()
    claim: dict[str, Any] = {
        "value": obs.value,
        "unit": spec.value_schema.unit,
        "text": text,
        "details": dict(obs.details),
        "question": str(obs.evidence.get("question") or ""),
    }
    if spec.code in {"walk_to_metro", "walk_to_beach"}:
        metric = re.search(r"(\d+(?:[.,]\d+)?)\s*(метр|м\b|км\b|километр)", text)
        claim["metric"] = "distance_m" if metric else "minutes"
        if metric:
            claim.update(
                value=float(metric[1].replace(",", ".")) * (1000 if metric[2].startswith(("км", "килом")) else 1),
                unit="m",
            )
        duration = re.search(r"(\d+(?:[.,]\d+)?)\s*(час|секунд)", text)
        if duration and not metric:
            claim["value"] = float(duration[1].replace(",", ".")) * (60 if duration[2] == "час" else 1 / 60)
        claim["ambiguous"] = bool(re.search(r"по прямой|на машин|на такси|от останов|от вокзал", text))
        claim["target"] = obs.details.get("station") or obs.details.get("beach")
        claim["ambiguous"] |= bool(re.search(r"метро\s+(?!\d|всего|около|примерно|пешком)[а-яa-z]", text))
        # ponytail: named endpoints in prose need clarification; structured station/beach is supported.
        claim["ambiguous"] |= bool(re.search(r"[«\"\']|станци[ияю]\s+(?!метро\b)\w+", text)) and not claim["target"]
    return claim


def check_steps(spec: FeatureSpec) -> list[ToolHint]:
    if spec.code == "parking":
        return [
            ToolHint(
                tool="knowledge.hotel_tags",
                args={"unit_id": "{unit_id}", "keys": PARKING_KEYS},
                value_path="result.tags.parking",
                transform="osm_yesno",
            )
        ]
    allowed = {
        "walk_to_metro": "route.walk_route",
        "walk_to_beach": "route.walk_route",
        "quiet_side": "noise.facade_noise",
    }
    return [s for s in spec.tool_hints if s.tool == allowed.get(spec.code)][:1]


def _sample(spec: FeatureSpec, claim: dict[str, Any], trace: dict[str, Any]) -> dict[str, Any]:
    env = trace.get("response") or {}
    result, evidence = env.get("result") or {}, env.get("evidence") or {}
    base: dict[str, Any] = {"comparable": False, "value": None}
    origin = {
        "route.walk_route": ("graphhopper", "geo_compute"),
        "noise.facade_noise": ("bcn_noise_map", "official_dataset"),
        "knowledge.hotel_tags": ("osm", "osm_tag"),
    }.get(trace["tool"])
    if origin != (env.get("source"), env.get("method")):
        return {**base, "reason": "Источник не является независимым для этого измерения"}
    if evidence.get("stale_cache") or env.get("source_version") in (None, "unknown"):
        return {**base, "reason": "Устаревший кэш или неизвестная версия источника"}
    if trace["tool"] == "route.walk_route":
        return _route_sample(spec, claim, result, evidence)
    if trace["tool"] == "noise.facade_noise":
        return _noise_sample(claim, result, evidence)
    return _parking_sample(claim, result, evidence) if trace["tool"] == "knowledge.hotel_tags" else base


def _parking_sample(claim: dict[str, Any], result: dict[str, Any], evidence: dict[str, Any]) -> dict[str, Any]:
    tags = result.get("tags") or {}
    if not evidence.get("identity_verified"):
        return {"comparable": False, "reason": "OSM-объект не связан явно с этим отелем"}
    value = {"yes": True, "no": False}.get(str(tags.get("parking")))
    if value is None:
        return {"comparable": False, "reason": "Отсутствие OSM-тега не доказывает отсутствие парковки"}
    qualifiers = []
    details = claim.get("details") or {}
    if claim["value"] is False and ("бесплат" in claim["text"] or "собствен" in claim["text"]):
        return {"comparable": False, "reason": "Отрицание условия парковки требует уточнения области утверждения"}
    if "бесплат" in claim["text"] or details.get("free") is True:
        qualifiers.append({"no": True, "yes": False}.get(str(tags.get("parking:fee"))))
    if "собствен" in claim["text"] or details.get("private") is True:
        qualifiers.append({"private": True, "public": False}.get(str(tags.get("parking:ownership"))))
    if value and any(v is None for v in qualifiers) and not any(v is False for v in qualifiers):
        return {"comparable": False, "reason": "Не подтверждены стоимость/принадлежность парковки"}
    return {"comparable": True, "value": value and all(v is True for v in qualifiers)}


async def verify_claims(ctx: Ctx, spec: FeatureSpec, unit: Unit, observations: list[Obs]) -> None:
    claims = [o for o in latest_per_source(observations) if o.method == "hotelier"]
    for obs in claims:
        if obs.evidence.get("spec_compatible") is False:
            continue
        previous = obs.evidence.get("verification") or {}
        checked_at = datetime.fromisoformat(previous["checked_at"]) if previous.get("checked_at") else None
        newest = max((o.observed_at for o in observations if o.method != "hotelier"), default=obs.observed_at)
        expired = checked_at and spec.ttl_days > 0 and ctx.clock.now() > checked_at + timedelta(days=spec.ttl_days)
        if checked_at and newest <= checked_at and not expired:
            continue
        await _verify_one(ctx, spec, unit, obs, observations)


async def _verify_one(ctx: Ctx, spec: FeatureSpec, unit: Unit, obs: Obs, existing: list[Obs]) -> None:
    claim = {**claim_of(obs, spec), "unit_id": unit.id, "level": unit.level}
    steps = check_steps(spec)
    try:
        got = await run_plan(
            steps,
            spec,
            ctx.mcp,
            unit_id=unit.id,
            hotel_id=unit.hotel_id,
            job_key=f"claim:{obs.id}:{ctx.clock.now().isoformat()}",
            trust=ctx.trust,
            now=ctx.clock.now(),
            timeout_s=ctx.limits.timeout_s,
        )
        traces, errors = got.tool_results, got.retryable + got.skipped
    except TimeoutError:
        traces, errors = [], ["timeout: independent source"]
        got = None
    samples = [_sample(spec, claim, t) for t in traces if "response" in t]
    extra_samples, extra_traces = _stored_checks(ctx, spec, existing) if not steps else ([], [])
    samples, traces = samples + extra_samples, traces + extra_traces
    outcomes = [decision(claim, sample) for sample in samples]
    status, reason = next(
        (o for o in outcomes if o[0] == "conflict"),
        next(
            (o for o in outcomes if o[0] == "confirmed"),
            outcomes[0] if outcomes else ("insufficient_evidence", "Нет сопоставимых независимых данных"),
        ),
    )
    proof = {
        "status": status,
        "reason": reason,
        "checked_at": ctx.clock.now().isoformat(),
        "claim": claim,
        "sources": traces,
        "comparisons": samples,
        "technical_errors": errors,
    }
    await _persist(ctx, obs, got, samples, proof, code=spec.code)


async def _persist(
    ctx: Ctx, obs: Obs, got: Any, samples: list[dict[str, Any]], proof: dict[str, Any], *, code: str
) -> None:
    async with ctx.uow() as repo:
        # Only comparable data becomes an observation; e.g. an airport/noise proxy cannot establish a conflict.
        if got:
            for independent, sample in zip(got.observations, samples, strict=False):
                if sample.get("comparable") and sample.get("value") is not None:
                    await repo.insert_observation(
                        replace(
                            independent,
                            evidence={**independent.evidence, "checked_claim_id": obs.id, "verification": proof},
                            details={**independent.details, "verification_status": proof["status"]},
                        )
                    )
        await repo.record_verification(obs.id, proof)
        INDEPENDENT_CHECKS.labels(code, proof["status"]).inc()


def _route_sample(
    spec: FeatureSpec, claim: dict[str, Any], result: dict[str, Any], evidence: dict[str, Any]
) -> dict[str, Any]:
    base: dict[str, Any] = {"comparable": False, "value": None}
    if claim.get("ambiguous") or evidence.get("profile") != "foot":
        return base
    target = claim.get("target")
    if target and str(target).casefold() != str(result.get("target_name")).casefold():
        return {**base, "reason": "Разные конечные станции/пляжи"}
    metric = claim.get("metric", "minutes")
    tolerance = max(30, 0.1 * float(result.get(metric) or 0)) if metric == "distance_m" else spec.value_schema.tolerance
    return {"comparable": True, "value": result.get(metric), "tolerance": tolerance}


def _noise_sample(claim: dict[str, Any], result: dict[str, Any], evidence: dict[str, Any]) -> dict[str, Any]:
    if re.search(r"закрыт|звукоизоляц|внутри|в номере", claim["text"] + " " + claim.get("question", "")):
        return {"comparable": False, "reason": "Карта измеряет наружный шум, не шумоизоляцию номера"}
    comparable = evidence.get("period") == "ln" and evidence.get("layer") == "total" and claim.get("level") == "facade"
    if isinstance(result.get("db"), int | float) and abs(result["db"] - 50) < 2:
        return {"comparable": False, "reason": "Уровень около границы 50 дБ; точности карты недостаточно"}
    return {"comparable": comparable, "value": result.get("quiet")}


def _stored_checks(
    ctx: Ctx, spec: FeatureSpec, observations: list[Obs]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if spec.code in {"quiet_side", "walk_to_metro", "walk_to_beach"}:
        return [], []
    samples, sources = [], []
    for obs in latest_per_source(observations):
        age = age_days(obs.observed_at, ctx.clock.now())
        strong = obs.confidence * freshness(age, spec.ttl_days) >= ctx.trust.conflict_min_confidence
        if obs.method != "official_dataset" or obs.value is None or not strong or is_expired(age, spec.ttl_days):
            continue
        samples.append({"comparable": True, "value": obs.value, "tolerance": spec.value_schema.tolerance})
        sources.append(
            {
                "tool": "stored_observation",
                "observation_id": obs.id,
                "source": obs.source,
                "method": obs.method,
                "observed_at": obs.observed_at.isoformat(),
                "evidence": dict(obs.evidence),
            }
        )
    return samples, sources
