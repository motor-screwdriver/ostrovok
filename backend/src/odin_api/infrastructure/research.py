"""Batched queue/question state for the hotels in one search page."""

from typing import Any

from odin_common.db.service_tables import jobs
from odin_common.db.tables import hotelier_questions as questions
from odin_common.db.tables import units
from sqlalchemy import Text, case, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.infrastructure.common import uuids


async def research_states(engine: AsyncEngine, hotel_ids: list[str], codes: list[str]) -> dict[str, dict[str, Any]]:
    if not hotel_ids or not codes:
        return {}
    code = jobs.c.payload["feature_code"].astext
    stmt = (
        select(units.c.hotel_id, jobs)
        .join(jobs, jobs.c.payload["unit_id"].astext == units.c.id.cast(Text))
        .where(
            units.c.hotel_id.in_(uuids(hotel_ids)),
            code.in_(codes),
            jobs.c.kind.in_(["collect", "verify", "ask_hotelier", "fan_out", "composite"]),
        )
        .ext(distinct_on(units.c.id, code, jobs.c.kind))
        .order_by(
            units.c.id,
            code,
            jobs.c.kind,
            case((jobs.c.status.in_(["queued", "running"]), 0), else_=1),
            jobs.c.id.desc(),
        )
    )
    async with engine.connect() as conn:
        rows = (await conn.execute(stmt)).all()
        opened = (
            await conn.execute(
                select(questions.c.hotel_id, questions.c.feature_code).where(
                    questions.c.hotel_id.in_(uuids(hotel_ids)),
                    questions.c.feature_code.in_(codes),
                    questions.c.status.in_(["open", "parsing"]),
                )
            )
        ).all()
    return _summarize(list(rows), list(opened))


def _summarize(rows: list[Any], opened: list[Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for row in rows:
        key = f"{row.hotel_id}/{row.payload['feature_code']}"
        active = row.status in {"queued", "running"}
        state = "running" if row.status == "running" else "queued" if active else "unconfirmed"
        errors = str((row.result or {}).get("skipped", "")) + (row.last_error or "")
        if (
            not active
            and row.kind == "collect"
            and any(word in errors.lower() for word in ("недоступ", "timeout", "unavailable", "connection", "http"))
        ):
            state = "unavailable"
        old = out.get(key)
        if old is None or (active and not old["active"]) or (state == "running" and old["state"] == "queued"):
            out[key] = {"state": state, "active": active}
    for row in opened:
        key = f"{row.hotel_id}/{row.feature_code}"
        if not out.get(key, {}).get("active"):
            out[key] = {"state": "awaiting_hotelier", "active": False}
    return out
