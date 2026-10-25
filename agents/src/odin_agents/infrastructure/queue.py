"""Очередь на таблице jobs: SELECT … FOR UPDATE SKIP LOCKED, ретраи с бэкоффом, dead-letter, lease."""

import json
import random
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy import String, bindparam, text
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_agents.application.ports import Job
from odin_agents.domain.transforms import backoff_seconds

CLAIM = text(
    "UPDATE jobs SET status='running', locked_by=:w, locked_at=now(), updated_at=now() "
    "WHERE id = (SELECT id FROM jobs WHERE status='queued' AND run_after <= now() AND kind NOT IN :skip "
    "ORDER BY priority, id FOR UPDATE SKIP LOCKED LIMIT 1) "
    "RETURNING id, kind, payload, idempotency_key, attempts, max_attempts"
).bindparams(bindparam("skip", expanding=True, type_=String))  # type_: пустой skip рендерится в CAST(NULL AS VARCHAR)
DONE = text(
    "UPDATE jobs SET status='done', result=CAST(:r AS jsonb), last_error=NULL, locked_by=NULL, updated_at=now() "
    "WHERE id=:id AND status='running' AND locked_by=:w AND attempts=:a"
)
FAIL = text(
    "UPDATE jobs SET status=:st, attempts=attempts+1, last_error=:e, locked_by=NULL, updated_at=now(), "
    "run_after=now() + make_interval(secs => :s) WHERE id=:id "
    "AND status='running' AND locked_by=:w AND attempts=:a"
)
# Ожидание лимита провайдера: attempts не растут, счётчик ожиданий копим в payload (см. MAX_DEFERS).
DEFER = text(
    "UPDATE jobs SET status='queued', payload=jsonb_set(payload, '{defers}', "
    "to_jsonb(COALESCE((payload->>'defers')::int, 0) + 1)), last_error=:e, locked_by=NULL, updated_at=now(), "
    "run_after=now() + make_interval(secs => :s) WHERE id=:id "
    "AND status='running' AND locked_by=:w AND attempts=:a"
)
LEASE = text(
    "UPDATE jobs SET status = CASE WHEN attempts+1 >= max_attempts THEN 'dead' ELSE 'queued' END, "
    "attempts=attempts+1, last_error='lease expired', locked_by=NULL, updated_at=now() "
    "WHERE status='running' AND locked_at < now() - make_interval(secs => :lease) "
    "AND pg_try_advisory_xact_lock(id)"
)
DEPTH = text("SELECT kind, status, count(*) FROM jobs GROUP BY kind, status")

MAX_DEFER_S: float = 86_400.0  # дольше суток ждать смысла нет — это уже не восстановление квоты
MAX_DEFERS = 48  # страховка от вечного ожидания: после потолка действуют обычные attempts


class JobQueue:
    def __init__(self, engine: AsyncEngine, worker_id: str, lease_s: float = 300.0) -> None:
        self.engine, self.worker_id, self.lease_s = engine, worker_id, lease_s

    async def claim(self, skip: Sequence[str] = ()) -> Job | None:
        async with self.engine.begin() as conn:
            r = (await conn.execute(CLAIM, {"w": self.worker_id, "skip": list(skip)})).first()
        return None if r is None else Job(r.id, r.kind, r.payload, r.idempotency_key, r.attempts, r.max_attempts)

    @asynccontextmanager
    async def processing(self, job: Job) -> AsyncIterator[bool]:
        # Session-lock удерживается весь handler, включая MCP; lease не переотдаёт живое задание.
        async with self.engine.connect() as conn:
            acquired = (await conn.execute(text("SELECT pg_try_advisory_lock(:id)"), {"id": job.id})).scalar()
            try:
                owned = (
                    await conn.execute(
                        text("SELECT 1 FROM jobs WHERE id=:id AND status='running' AND locked_by=:w AND attempts=:a"),
                        {"id": job.id, "w": self.worker_id, "a": job.attempts},
                    )
                ).scalar()
                yield bool(acquired and owned)
            finally:
                if acquired:
                    await conn.execute(text("SELECT pg_advisory_unlock(:id)"), {"id": job.id})

    async def done(self, job: Job, result: dict[str, Any]) -> None:
        async with self.engine.begin() as conn:
            await conn.execute(
                DONE,
                {
                    "id": job.id,
                    "w": self.worker_id,
                    "a": job.attempts,
                    "r": json.dumps(result, default=str, ensure_ascii=False),
                },
            )

    async def fail(self, job: Job, error: str, *, dead: bool = False, retry_after_s: float | None = None) -> str:
        """attempts+1 и бэкофф; при исчерпании попыток (или dead=True) — dead-letter. → новый статус."""
        status = "dead" if dead or job.last_attempt else "queued"
        delay = max(backoff_seconds(job.attempts + 1, random.random()), retry_after_s or 0)
        async with self.engine.begin() as conn:
            await conn.execute(
                FAIL,
                {"id": job.id, "w": self.worker_id, "a": job.attempts, "st": status, "e": error[:2000], "s": delay},
            )
        return status

    async def defer(self, job: Job, error: str, retry_after_s: float) -> str:
        """Лимит LLM-провайдера: job ждёт реального восстановления квоты, attempts не тратятся.
        Слишком долгое или бесконечное ожидание отсекается: → fail() с обычными попытками."""
        if retry_after_s > MAX_DEFER_S or int(job.payload.get("defers", 0)) + 1 > MAX_DEFERS:
            return await self.fail(job, error)
        async with self.engine.begin() as conn:
            await conn.execute(
                DEFER,
                {
                    "id": job.id,
                    "w": self.worker_id,
                    "a": job.attempts,
                    "e": error[:2000],
                    "s": max(1.0, retry_after_s),
                },
            )
        return "queued"

    async def requeue_stale(self) -> int:
        """Задачи, зависшие в running дольше lease (воркер умер), возвращаются в очередь."""
        async with self.engine.begin() as conn:
            return (await conn.execute(LEASE, {"lease": self.lease_s})).rowcount

    async def depth(self) -> list[tuple[str, str, int]]:
        async with self.engine.connect() as conn:
            return [(r[0], r[1], r[2]) for r in (await conn.execute(DEPTH)).all()]
