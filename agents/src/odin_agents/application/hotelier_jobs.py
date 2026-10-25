"""Задачи агента отельера: ask_hotelier, hotelier_answer, fact_review."""

import hashlib
import re
from typing import Any

from odin_common.catalog import FeatureSpec
from odin_common.feature_policy import safe_feature_text
from odin_common.feature_value import is_test_evidence, valid_value

from odin_agents.application.claim_verification import claim_of
from odin_agents.application.collect_jobs import enqueue_verify
from odin_agents.application.context import Ctx
from odin_agents.application.hotelier_text import compose_question, parse_reply
from odin_agents.application.ports import DeadLetter, Job, NewObs, Repo, Unit
from odin_agents.application.room_sync import inherit_facade_values
from odin_agents.domain.fold import Obs, Scalar
from odin_agents.domain.trust import confidence
from odin_agents.metrics import HOTELIER_ANSWERS

MAX_ROOMS = 60


async def _load(repo: Repo, code: str, unit_id: str | None, hotel_id: str) -> tuple[FeatureSpec, Unit]:
    spec = await repo.get_spec(code)
    unit = await repo.get_unit(unit_id) if unit_id else None
    if unit_id and unit is None:
        raise DeadLetter(f"нет юнита {unit_id}")
    if unit is None:
        unit = next((u for u in await repo.hotel_units(hotel_id) if u.level == "hotel"), None)
    if spec is None or unit is None or unit.hotel_id != hotel_id:
        raise DeadLetter(f"нет признака {code} или юнита отеля {hotel_id}")
    return spec, unit


async def handle_ask(ctx: Ctx, job: Job) -> dict[str, Any]:
    p = job.payload
    async with ctx.uow() as repo:
        spec, unit = await _load(repo, p["feature_code"], p.get("unit_id"), p["hotel_id"])
        if spec.ask_hotelier is None and p.get("reason") != "conflict":
            return {"skipped": "у признака нет вопроса отельеру"}
        template = spec.ask_hotelier.template_ru if spec.ask_hotelier else ""
        if not safe_feature_text(" ".join((spec.title_ru, spec.description_ru, template))):
            return {"skipped": "недопустимый вопрос"}
        current = await repo.get_value(unit.id, spec.code)
    conflict = current.conflict if current else None
    question, by = await compose_question(
        ctx.llm, spec, unit.label, conflict, ctx.limits.budget(), rephrase=ctx.rephrase_questions
    )
    if not safe_feature_text(question):
        return {"skipped": "недопустимый вопрос"}
    async with ctx.uow() as repo:
        await repo.get_unit(unit.id)  # сериализуем проверку и создание вопроса после LLM
        if await repo.has_open_question(p["hotel_id"], spec.code, unit.id):
            return {"skipped": "вопрос уже открыт"}
        qid = await repo.insert_question(
            {
                "hotel_id": p["hotel_id"],
                "feature_code": spec.code,
                "unit_id": unit.id,
                "reason": p.get("reason", "manual"),
                "question": question,
                "context": {"unit_label": unit.label, "conflict": conflict, "composed_by": by},
            }
        )
        await ctx.channel.deliver(repo, qid)
    return {"question_id": qid, "composed_by": by}


def hotelier_obs(
    ctx: Ctx,
    spec: FeatureSpec,
    unit_id: str,
    value: Scalar,
    *,
    details: dict[str, Any],
    key: str,
    evidence: dict[str, Any],
) -> NewObs:
    if not valid_value(spec, value):
        raise ValueError("ответ не по схеме признака")
    now = ctx.clock.now()
    if spec.code in {"walk_to_metro", "walk_to_beach"}:
        claim = claim_of(Obs("", value, "hotelier", "hotelier", 0, now, details, evidence), spec)
        value = None if claim.get("metric") == "distance_m" else claim["value"]
        details = {**details, "claim": claim}
    return NewObs(
        unit_id=unit_id,
        feature_code=spec.code,
        value=value,
        details=details,
        source="hotelier",
        source_version=now.date().isoformat(),
        method="hotelier",
        confidence=confidence(ctx.trust, "hotelier", "hotelier", now, now, spec.ttl_days),
        observed_at=now,
        idempotency_key=f"{key}:hotelier:0",
        evidence={**evidence, "feature_spec_version": spec.version},
    )


def room_numbers(rooms: str | None) -> list[str]:
    """«501-510» → ["501", …, "510"]; бессмысленный диапазон → []."""
    m = re.fullmatch(r"(\d{2,4})-(\d{2,4})", rooms or "")
    if not m:
        return []
    a, b = int(m.group(1)), int(m.group(2))
    return [str(n) for n in range(a, b + 1)] if 0 <= b - a < MAX_ROOMS else []


async def _derive_rooms(ctx: Ctx, repo: Repo, unit: Unit, rooms: list[str], qid: str) -> int:
    """Номера названы — они наследуют известные признаки своего фасада (вычисленный вид и т.п.)."""
    return await inherit_facade_values(ctx, repo, unit, qid) if rooms else 0


async def handle_answer(ctx: Ctx, job: Job) -> dict[str, Any]:
    qid = job.payload["question_id"]
    async with ctx.uow() as repo:
        q = await repo.get_question(qid)
        if q is None or not q.get("answer_text"):
            raise DeadLetter(f"нет вопроса {qid} или ответа на него")
        spec, unit = await _load(repo, q["feature_code"], q.get("unit_id"), q["hotel_id"])
    parsed = await parse_reply(ctx.llm, spec, q["question"], q["answer_text"], ctx.limits.budget())
    HOTELIER_ANSWERS.labels(str(parsed["understood"]).lower(), parsed["parser"]).inc()
    async with ctx.uow() as repo:
        if not parsed["understood"]:  # вопрос остаётся открытым, наблюдение не пишем
            await repo.update_question(qid, parsed=parsed, status="open")
            return {"understood": False, "note": parsed["note"]}
        await repo.update_question(qid, parsed=parsed, status="answered", answered_at=ctx.clock.now())
        evidence = {
            "quote": q["answer_text"],
            "question": q["question"],
            "question_id": qid,
            "answered_by": q.get("answered_by") or "hotelier",
        }
        obs = hotelier_obs(
            ctx,
            spec,
            unit.id,
            parsed["value"],
            details=parsed["details"],
            key=f"answer:{qid}:{hashlib.sha256(q['answer_text'].encode()).hexdigest()}",
            evidence=evidence,
        )
        await repo.insert_observation(obs)
        rooms = room_numbers(parsed["fields"].get("rooms")) if unit.level == "facade" else []
        if is_test_evidence(evidence):
            rooms = []
        added = await repo.add_room_units(unit.hotel_id, unit.facade_side, rooms) if rooms else 0
        await enqueue_verify(repo, unit.id, spec.code)
        derived = await _derive_rooms(ctx, repo, unit, rooms, qid)
    return {"understood": True, "value": parsed["value"], "rooms_added": added, "room_obs": derived}


async def _review_value(ctx: Ctx, spec: FeatureSpec, p: dict[str, Any], current: Any) -> tuple[Any, dict[str, Any]]:
    if p["action"] == "confirm":
        return current.value, dict(current.details)
    if p.get("value") is not None:
        return p["value"], {}
    if p.get("text"):
        parsed = await parse_reply(ctx.llm, spec, "Исправление факта из кабинета", p["text"], ctx.limits.budget())
        return parsed["value"], parsed["details"]
    return None, {}


async def handle_fact_review(ctx: Ctx, job: Job) -> dict[str, Any]:
    p = job.payload
    async with ctx.uow() as repo:
        spec, unit = await _load(repo, p["feature_code"], p.get("unit_id"), p["hotel_id"])
        current = await repo.get_value(unit.id, spec.code)
    version = current.version if current else 0
    if version != p["expected_version"]:
        return {"status": "version_conflict", "current_version": version}
    if p["action"] == "confirm" and current is None:
        return {"status": "nothing_to_confirm"}
    value, details = await _review_value(ctx, spec, p, current)
    if value is None or not valid_value(spec, value):
        return {"status": "not_understood"}
    evidence = {"review": p["action"], "quote": p.get("text") or "", "answered_by": "hotelier"}
    async with ctx.uow() as repo:
        await repo.insert_observation(
            hotelier_obs(ctx, spec, unit.id, value, details=details, key=job.key, evidence=evidence)
        )
        await enqueue_verify(repo, unit.id, spec.code)
    return {"status": "accepted", "value": value}
