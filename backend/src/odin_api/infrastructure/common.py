"""Мелкие помощники адаптеров: приведение значений БД к JSON и постановка задач в очередь."""

from datetime import datetime
from typing import Any
from uuid import UUID

from odin_common.db.service_tables import jobs
from odin_common.db.tables import hotel_source_links, hotels
from sqlalchemy import ColumnElement, exists, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncConnection


def iso(dt: datetime | None) -> str | None:
    return dt.isoformat() if dt else None


def sid(value: Any) -> str | None:
    return None if value is None else str(value)


def listed() -> ColumnElement[bool]:
    """Отель показывается в списках и поиске: пайплайн не пометил его дубликатом или не-отелем
    (hotel_source_links.raw.exclude). По прямой ссылке /hotels/{id} он остаётся доступен."""
    link = hotel_source_links
    return ~exists().where(link.c.hotel_id == hotels.c.id, link.c.raw.has_key("exclude"))


def uuids(ids: list[str]) -> list[UUID]:
    return [UUID(i) for i in ids]


async def enqueue(conn: AsyncConnection, kind: str, payload: dict[str, Any], key: str, priority: int) -> int:
    """INSERT ... ON CONFLICT по idempotency_key: повтор возвращает id уже существующей задачи."""
    stmt = insert(jobs).values(kind=kind, payload=payload, idempotency_key=key, priority=priority)
    stmt = stmt.on_conflict_do_update(index_elements=[jobs.c.idempotency_key], set_={"updated_at": func.now()})
    return int((await conn.execute(stmt.returning(jobs.c.id))).scalar_one())
