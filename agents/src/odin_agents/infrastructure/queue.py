"""Очередь на таблице jobs: SELECT … FOR UPDATE SKIP LOCKED, ретраи с бэкоффом, dead-letter, lease."""

import json
import random
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_agents.application.ports import Job
from odin_agents.domain.transforms import backoff_seconds

CLAIM = text(
    "UPDATE jobs SET status='running', locked_by=:w, locked_at=now(), updated_at=now() "
    "WHERE id = (SELECT id FROM jobs WHERE status='queued' AND run_after <= now() "
    "ORDER BY priority, id FOR UPDATE SKIP LOCKED LIMIT 1) "
    "RETURNING id, kind, payload, idempotency_key, attempts, max_attempts"
)
DONE = text("UPDATE jobs SET status='done', result=CAST(:r AS jsonb), locked_by=NULL, updated_at=now() WHERE id=:id")
FAIL = text(
    "UPDATE jobs SET status=:st, attempts=attempts+1, last_error=:e, locked_by=NULL, updated_at=now(), "
    "run_after=now() + make_interval(secs => :s) WHERE id=:id"
)
LEASE = text(
    "UPDATE jobs SET status = CASE WHEN attempts+1 >= max_attempts THEN 'dead' ELSE 'queued' END, "
    "attempts=attempts+1, last_error='lease expired', locked_by=NULL, updated_at=now() "
    "WHERE status='running' AND locked_at < now() - make_interval(secs => :lease)"
)
DEPTH = text("SELECT kind, status, count(*) FROM jobs GROUP BY kind, status")


class JobQueue:
    def __init__(self, engine: AsyncEngine, worker_id: str, lease_s: float = 300.0) -> None:
        self.engine, self.worker_id, self.lease_s = engine, worker_id, lease_s

    async def claim(self) -> Job | None:
        async with self.engine.begin() as conn:
            r = (await conn.execute(CLAIM, {"w": self.worker_id})).first()
        return None if r is None else Job(r.id, r.kind, r.payload, r.idempotency_key, r.attempts, r.max_attempts)

    async def done(self, job: Job, result: dict[str, Any]) -> None:
        async with self.engine.begin() as conn:
            await conn.execute(DONE, {"id": job.id, "r": json.dumps(result, default=str, ensure_ascii=False)})

    async def fail(self, job: Job, error: str, *, dead: bool = False) -> str:
        """attempts+1 и бэкофф; при исчерпании попыток (или dead=True) — dead-letter. → новый статус."""
        status = "dead" if dead or job.last_attempt else "queued"
        delay = backoff_seconds(job.attempts + 1, random.random())
        async with self.engine.begin() as conn:
            await conn.execute(FAIL, {"id": job.id, "st": status, "e": error[:2000], "s": delay})
        return status

    async def requeue_stale(self) -> int:
        """Задачи, зависшие в running дольше lease (воркер умер), возвращаются в очередь."""
        async with self.engine.begin() as conn:
            return (await conn.execute(LEASE, {"lease": self.lease_s})).rowcount

    async def depth(self) -> list[tuple[str, str, int]]:
        async with self.engine.connect() as conn:
            return [(r[0], r[1], r[2]) for r in (await conn.execute(DEPTH)).all()]
