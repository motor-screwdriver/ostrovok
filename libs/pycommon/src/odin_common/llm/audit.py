"""Аудит вызовов LLM в Postgres: кто (IP, User-Agent, маршрут из contextvars запроса) и что (purpose, текст, токены, ₽).

Запись идёт фоновой задачей: не задерживает ответ, переживает отмену по таймауту и не роняет вызов при сбое БД.
"""

import asyncio
from typing import Any

import structlog
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from odin_common.db.service_tables import llm_audit

PROMPT_CHARS = 2000
CALLER_FIELDS = ("service", "client_ip", "user_agent", "route", "request_id")


class LLMAudit:
    def __init__(self, dsn: str) -> None:
        self.engine = create_async_engine(dsn, poolclass=NullPool)
        self.pending: set[asyncio.Task[None]] = set()

    def record(self, **row: Any) -> None:
        caller = structlog.contextvars.get_contextvars()
        row |= {k: caller.get(k) for k in CALLER_FIELDS} | {"prompt": (row.get("prompt") or "")[:PROMPT_CHARS]}
        task = asyncio.create_task(self._insert(row))
        self.pending.add(task)
        task.add_done_callback(self.pending.discard)

    async def _insert(self, row: dict[str, Any]) -> None:
        try:
            async with self.engine.begin() as conn:
                await conn.execute(llm_audit.insert().values(**row))
        except (SQLAlchemyError, OSError) as exc:
            structlog.get_logger().warning("llm_audit_failed", error=type(exc).__name__, purpose=row["purpose"])
