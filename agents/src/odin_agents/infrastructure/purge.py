"""SQL чистки выдуманных симулятором ответов (одноразовая команда `purge-invented`)."""

import uuid

from odin_common.db import tables as t
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_agents.application.purge import SimAnswer, unit_side
from odin_agents.infrastructure.repo import PgRepo


async def simulator_answers(conn: AsyncConnection) -> list[SimAnswer]:
    q, u = t.hotelier_questions, t.units
    stmt = (
        select(q.c.id, q.c.hotel_id, q.c.unit_id, q.c.feature_code, u.c.level, u.c.facade_side)
        .select_from(q.outerjoin(u, u.c.id == q.c.unit_id))
        .where(q.c.answered_by == "simulator")
    )
    return [
        SimAnswer(
            str(r.id),
            str(r.hotel_id),
            None if r.unit_id is None else str(r.unit_id),
            r.feature_code,
            unit_side(r.level, r.facade_side),
        )
        for r in await conn.execute(stmt)
    ]


async def _drop_rooms(conn: AsyncConnection, items: list[SimAnswer]) -> int:
    """Комнаты, созданные из выдуманного rooms_facing; если на фасаде остался настоящий ответ — не трогаем."""
    o, u = t.observations, t.units
    dropped = 0
    for hotel_id, side, unit_id in {(a.hotel_id, a.side, a.unit_id) for a in items if a.feature_code == "rooms_facing"}:
        if unit_id is None:
            continue
        left = select(func.count()).where(
            o.c.unit_id == uuid.UUID(unit_id), o.c.feature_code == "rooms_facing", o.c.source == "hotelier"
        )
        if (await conn.execute(left)).scalar_one():
            continue
        rooms = select(u.c.id).where(u.c.hotel_id == uuid.UUID(hotel_id), u.c.level == "room", u.c.facade_side == side)
        ids = [r.id for r in await conn.execute(rooms)]
        if ids:  # история значений не привязана внешним ключом; наблюдения и значения уйдут каскадом
            await conn.execute(delete(t.feature_value_history).where(t.feature_value_history.c.unit_id.in_(ids)))
            await conn.execute(delete(u).where(u.c.id.in_(ids)))
        dropped += len(ids)
    return dropped


async def purge(conn: AsyncConnection, items: list[SimAnswer]) -> dict[str, int]:
    """Удалить наблюдения выдуманных ответов, вернуть вопросы в open, убрать лишние комнаты, поставить verify."""
    if not items:
        return {"questions": 0, "observations": 0, "rooms": 0, "verify": 0}
    o, q = t.observations, t.hotelier_questions
    qids = [a.question_id for a in items]
    deleted = await conn.execute(
        delete(o)
        .where(o.c.source == "hotelier", o.c.evidence["question_id"].astext.in_(qids))
        .returning(o.c.unit_id, o.c.feature_code)
    )
    rows = deleted.all()
    touched = {(str(r.unit_id), r.feature_code) for r in rows}
    touched |= {(a.unit_id, a.feature_code) for a in items if a.unit_id}
    await conn.execute(
        update(q)
        .where(q.c.id.in_([uuid.UUID(i) for i in qids]))
        .values(status="open", answer_text=None, parsed=None, answered_at=None, answered_by=None)
    )
    rooms = await _drop_rooms(conn, items)
    repo, queued = PgRepo(conn), 0
    for unit_id, code in sorted(touched):
        last = await repo.last_observation_at(unit_id, code)
        key = f"verify:{unit_id}:{code}:purge:{last}"
        queued += await repo.enqueue("verify", {"unit_id": unit_id, "feature_code": code}, key)
    return {"questions": len(qids), "observations": len(rows), "rooms": rooms, "verify": queued}
