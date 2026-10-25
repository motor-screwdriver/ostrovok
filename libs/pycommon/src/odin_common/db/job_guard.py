"""Повторные запросы сбора одной пары объединяются, пока предыдущее задание активно."""

from typing import Any

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_common.db.service_tables import jobs


async def collection_active(conn: AsyncConnection, payload: dict[str, Any]) -> bool:
    if not {"unit_id", "feature_code"} <= payload.keys():
        return False
    key = f"collect:{payload['unit_id']}:{payload['feature_code']}"
    await conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:k, 0))"), {"k": key})
    stmt = (
        select(jobs.c.id)
        .where(
            jobs.c.kind == "collect",
            jobs.c.status.in_(["queued", "running"]),
            jobs.c.payload["unit_id"].astext == payload["unit_id"],
            jobs.c.payload["feature_code"].astext == payload["feature_code"],
        )
        .limit(1)
    )
    return (await conn.execute(stmt)).first() is not None
