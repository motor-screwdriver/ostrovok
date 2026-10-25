"""Запросы актуализации: устаревшие значения, unknown к перепроверке, новые версии источников."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from odin_common.db import tables as t
from sqlalchemy import and_, func, insert, or_, select, text, update
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_agents.domain.source_map import outdated, watched_sources

# Ступенчатый backoff перепроверок stale (часы до следующей попытки после n-й неудачной): мёртвый источник
# не долбим каждый час. Попытка = collect-задача с токеном refresh (rYYYYMMDDHH) новее последнего наблюдения.
STALE_BACKOFF_H = (1, 6, 24, 72, 168)
_TOKEN = r":r(\d{10})$"


def backoff_due(attempts: list[datetime], now: datetime) -> bool:
    """attempts — моменты (по часам приложения) неудачных перепроверок. Пора ли пробовать снова."""
    if not attempts:
        return True
    step = timedelta(hours=STALE_BACKOFF_H[min(len(attempts), len(STALE_BACKOFF_H)) - 1])
    return now - max(attempts) >= step


async def _attempts(c: AsyncConnection) -> dict[tuple[str, str], list[datetime]]:
    rows = await c.execute(
        text(
            "SELECT payload->>'unit_id', payload->>'feature_code', array_agg(substring(idempotency_key from :rx)) "
            "FROM jobs WHERE kind = 'collect' AND idempotency_key ~ :rx GROUP BY 1, 2"
        ),
        {"rx": _TOKEN},
    )
    return {(r[0], r[1]): [datetime.strptime(tok, "%Y%m%d%H").replace(tzinfo=UTC) for tok in r[2]] for r in rows.all()}


async def mark_stale(c: AsyncConnection, now: datetime) -> list[tuple[str, str]]:
    """Истёкший next_check_at → stale + история (unknown не трогаем: ему нужна перепроверка, а не пометка).
    → stale-пары, которые пора перепроверить: сбор мог упасть — повторяем с новым токеном refresh,
    но с нарастающей паузой (STALE_BACKOFF_H) после каждой неудачной попытки."""
    v = t.feature_values
    cond = and_(v.c.next_check_at.is_not(None), v.c.next_check_at < now, v.c.status.not_in(["stale", "unknown"]))
    fresh = (
        await c.execute(
            update(v)
            .where(cond)
            .values(status="stale", version=v.c.version + 1, updated_at=func.now())
            .returning(v.c.unit_id, v.c.feature_code, v.c.value, v.c.details, v.c.confidence)
        )
    ).all()
    for r in fresh:
        await c.execute(
            insert(t.feature_value_history).values(
                unit_id=r.unit_id,
                feature_code=r.feature_code,
                value=r.value,
                details=r.details,
                confidence=r.confidence,
                status="stale",
            )
        )
    o = t.observations
    last_obs = select(func.max(o.c.observed_at)).where(o.c.unit_id == v.c.unit_id, o.c.feature_code == v.c.feature_code)
    every = (
        await c.execute(select(v.c.unit_id, v.c.feature_code, last_obs.scalar_subquery()).where(v.c.status == "stale"))
    ).all()
    tried = await _attempts(c)
    due = []
    for unit_id, code, seen in every:
        # успешная перепроверка оставляет наблюдение новее попытки — старые попытки не считаются
        fails = [a for a in tried.get((str(unit_id), code), []) if seen is None or a > seen]
        if backoff_due(fails, now):
            due.append((str(unit_id), code))
    return due


async def due_unknown(c: AsyncConnection, now: datetime) -> list[tuple[str, str]]:
    """unknown, у которых пора перепроверить (next_check_at истёк или не задан у старых строк)."""
    v = t.feature_values
    due = or_(v.c.next_check_at.is_(None), v.c.next_check_at < now)
    rows = await c.execute(select(v.c.unit_id, v.c.feature_code).where(v.c.status == "unknown", due))
    return [(str(r.unit_id), r.feature_code) for r in rows]


async def outdated_by_source(c: AsyncConnection) -> list[tuple[str, str, str]]:
    """Последнее наблюдение (юнит, признак, источник) с source_version, отличной от реестровой (см. source_map)."""
    q = text(
        "SELECT DISTINCT ON (unit_id, feature_code, source) unit_id::text, feature_code, source, source_version "
        "FROM observations WHERE source = ANY(:sources) "
        "ORDER BY unit_id, feature_code, source, created_at DESC"
    )
    versions = {r[0]: r[1] for r in (await c.execute(text("SELECT source, version FROM source_versions"))).all()}
    rows = (await c.execute(q, {"sources": watched_sources(versions)})).all()
    latest = [(r[0], r[1], r[2], r[3]) for r in rows]
    return outdated(latest, versions)


async def record_verification(conn: AsyncConnection, observation_id: uuid.UUID, proof: dict[str, Any]) -> None:
    from sqlalchemy import bindparam  # noqa: PLC0415
    from sqlalchemy.dialects.postgresql import JSONB  # noqa: PLC0415

    await conn.execute(
        update(t.observations)
        .where(t.observations.c.id == observation_id)
        .values(evidence=t.observations.c.evidence.op("||")(bindparam("proof", type_=JSONB))),
        {"proof": {"verification": proof}},
    )


def observation_row(row: Any) -> Any:
    from odin_agents.domain.fold import Obs  # noqa: PLC0415

    evidence = row.evidence or {}
    compatible = (
        evidence["feature_spec_version"] == row.spec_version
        if "feature_spec_version" in evidence
        else row.observed_at >= row.spec_updated_at
    )
    return Obs(
        str(row.id),
        row.value,
        row.source,
        row.method,
        row.confidence,
        row.observed_at,
        row.details,
        {**evidence, "spec_compatible": compatible},
    )
