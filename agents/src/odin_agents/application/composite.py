"""Составные признаки: значение поверх наблюдений частей, каждое утверждение — со ссылкой на observation_id.
LLM (если есть) формулирует итог и утверждения; валидатор отбрасывает ссылки на несуществующие наблюдения.
Фолбэк — правило «все части true»."""

import hashlib
from typing import Any

from odin_common.catalog import FeatureSpec
from odin_common.llm import LLMRequest

from odin_agents.application.collect_jobs import enqueue_verify
from odin_agents.application.context import Ctx
from odin_agents.application.llm_call import call_json
from odin_agents.application.ports import DeadLetter, Job, NewObs, Repo
from odin_agents.domain.trust import confidence


def satisfied(part: FeatureSpec, value: Any) -> bool | None:
    """Выполнено ли условие части: булево — само значение; число — по порогу запроса части (lte/gte)."""
    if value is None or isinstance(value, bool):
        return value
    limit = part.query.default_value
    if isinstance(value, str) or isinstance(limit, bool | str) or limit is None:
        return value == limit if isinstance(value, str) else True
    return bool(value <= limit if part.query.default_op == "lte" else value >= limit)


async def part_state(repo: Repo, hotel_id: str, part: FeatureSpec) -> dict[str, Any]:
    """Значение части для отеля: у фасадных частей — лучшее по фасадам (любой true → true).
    В расчёт идут только known-значения: unknown/conflict/stale — «данных по части нет»."""
    level = "facade" if part.level == "facade" else "hotel"
    units = [u for u in await repo.hotel_units(hotel_id) if u.level == level]
    found = [(u.id, await repo.get_value(u.id, part.code)) for u in units]
    vals = [(uid, v) for uid, v in found if v is not None and v.value is not None and v.status == "known"]
    if not vals:
        return {"code": part.code, "value": None, "ok": None, "confidence": 0.0, "observation_ids": []}
    best = max(vals, key=lambda x: (x[1].value is True, x[1].confidence))
    value = best[1].value
    return {
        "code": part.code,
        "value": value,
        "ok": satisfied(part, value),
        "confidence": round(best[1].confidence, 4),
        "observation_ids": best[1].observation_ids,
        "unit_id": best[0],
    }


# Составные признаки со свёрткой «достаточно любой части» (остальные — «все части»)
ANY_OF = frozenset({"landmark_view"})


def rule_value(parts: list[dict[str, Any]], any_of: bool = False) -> bool | None:
    """«Все части»: любая не выполнена → false (вердикт ясен); нет данных по части → None; иначе true.
    «Любая из» (any_of): хоть одна true → true; все false → false; иначе нет данных."""
    if any_of:
        if any(p["ok"] is True for p in parts):
            return True
        return False if parts and all(p["ok"] is False for p in parts) else None
    if any(p["ok"] is False for p in parts):
        return False
    return None if any(p["ok"] is None for p in parts) else True


def rule_confidence(parts: list[dict[str, Any]], value: bool, any_of: bool = False) -> float:
    """Уверенность составного = уверенность частей, на которых держится вердикт.
    Достаточно одной части (false при «все части», true при «любая из») — берём сильнейшую из решающих;
    иначе вердикт держится на всех частях — берём слабейшую."""
    one_suffices = value is any_of
    deciding = [p["confidence"] for p in parts if p["ok"] is value] if one_suffices else []
    if deciding:
        return float(max(deciding))
    return float(min((p["confidence"] for p in parts if p["ok"] is not None), default=0.0))


SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["value", "claims"],
    "properties": {
        "value": {"type": ["boolean", "null"]},
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["text", "observation_id"],
                "properties": {"text": {"type": "string"}, "observation_id": {"type": "string"}},
            },
        },
    },
}


async def decide(
    ctx: Ctx, spec: FeatureSpec, parts: list[dict[str, Any]]
) -> tuple[bool | None, list[dict[str, str]], str]:
    known = {i for p in parts for i in p["observation_ids"]}

    def parse(data: dict[str, Any]) -> tuple[bool | None, list[dict[str, str]]]:
        claims = [{"text": str(c["text"]), "observation_id": str(c["observation_id"])} for c in data["claims"]]
        bad = [c["observation_id"] for c in claims if c["observation_id"] not in known]
        if bad or not claims:
            raise ValueError(f"утверждения должны ссылаться на существующие observation_id; неверные: {bad}")
        value = data["value"]
        return (None if value is None else bool(value)), claims

    req = LLMRequest(
        purpose="composite",
        tier="smart",
        system="Ты аналитик. По значениям частей реши, выполняется ли составной признак. Каждое утверждение — "
        "со ссылкой на observation_id из списка. Нет данных — value=null.",
        user=f"Признак: {spec.description_ru}\nЧасти: {parts}"
        + ("\nПравило: достаточно любой одной части." if spec.code in ANY_OF else ""),
        schema=SCHEMA,
        replay_key=f"{spec.code}:{sorted(known)}",
    )
    got = await call_json(ctx.llm, req, parse, ctx.limits.budget())
    if got is not None:
        return got[0], got[1], "llm"
    claims = [
        {"text": f"{p['code']}: {p['value']}", "observation_id": i} for p in parts for i in p["observation_ids"][:1]
    ]
    return rule_value(parts, spec.code in ANY_OF), claims, "rule"


async def handle_composite(ctx: Ctx, job: Job) -> dict[str, Any]:
    unit_id, code = job.payload["unit_id"], job.payload["feature_code"]
    async with ctx.uow() as repo:
        spec, unit = await repo.get_spec(code), await repo.get_unit(unit_id)
        if spec is None or unit is None or not spec.composite_of:
            raise DeadLetter(f"нет составного признака {code} или юнита {unit_id}")
        part_specs = [p for p in [await repo.get_spec(c) for c in spec.composite_of] if p is not None]
        parts = [await part_state(repo, unit.hotel_id, p) for p in part_specs]
    value, claims, by = await decide(ctx, spec, parts)
    if value is None:
        return {"skipped": "не по всем частям есть данные", "by": by}
    now, refresh = ctx.clock.now(), job.payload.get("refresh", "")
    source = "llm_composite" if by == "llm" else "rules_composite"
    # качество правила (источник × метод) × уверенность частей: составной не надёжнее своих частей
    conf = confidence(ctx.trust, source, "composite", now, now, spec.ttl_days) * rule_confidence(
        parts, value, spec.code in ANY_OF
    )
    marker = ",".join(sorted(i for p in parts for i in p["observation_ids"]))
    obs = NewObs(
        unit_id=unit_id,
        feature_code=code,
        value=value,
        source=source,
        source_version=now.date().isoformat(),
        method="composite",
        observed_at=now,
        confidence=conf,
        idempotency_key=f"composite:{unit_id}:{code}:{hash_marker(marker)}:{refresh}:composite:0",
        evidence={"claims": claims, "parts": parts, "by": by},
    )
    async with ctx.uow() as repo:
        await repo.insert_observation(obs)
        await enqueue_verify(repo, unit_id, code)
    return {"value": value, "by": by}


def hash_marker(marker: str) -> str:
    return hashlib.sha1(marker.encode()).hexdigest()[:16]
