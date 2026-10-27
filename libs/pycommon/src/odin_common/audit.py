"""Аудит в Postgres: кто (IP, User-Agent, маршрут из contextvars запроса) и что сделал — HTTP-запрос или вызов LLM.

Запись идёт фоновой задачей: не задерживает ответ, переживает отмену по таймауту и не роняет запрос при сбое БД.
"""

import asyncio
from typing import Any

import structlog
from sqlalchemy import Table
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

TEXT_CHARS = 2000
CALLER_FIELDS = ("service", "client_ip", "user_agent", "route", "request_id")


class AuditLog:
    def __init__(self, dsn: str, table: Table) -> None:
        self.engine = create_async_engine(dsn, poolclass=NullPool)
        self.table = table
        self.pending: set[asyncio.Task[None]] = set()

    def record(self, **row: Any) -> None:
        caller = structlog.contextvars.get_contextvars()
        row = {k: caller.get(k) for k in CALLER_FIELDS if k in self.table.c} | row  # явные поля важнее контекста
        # Postgres text не принимает NUL — такие байты приходят в телах от сканеров и schemathesis
        row = {k: v[:TEXT_CHARS].replace("\x00", "") if isinstance(v, str) else v for k, v in row.items()}
        task = asyncio.create_task(self._insert(row))
        self.pending.add(task)
        task.add_done_callback(self.pending.discard)

    async def _insert(self, row: dict[str, Any]) -> None:
        try:
            async with self.engine.begin() as conn:
                await conn.execute(self.table.insert().values(**row))
        except (SQLAlchemyError, OSError) as exc:
            structlog.get_logger().warning("audit_failed", table=self.table.name, error=type(exc).__name__)
