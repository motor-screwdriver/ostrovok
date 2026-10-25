"""Каталог признаков с покрытием и очередь задач нового признака."""

from datetime import datetime, timedelta
from typing import Any

from odin_common.catalog import unit_level
from odin_common.clock import Clock, SystemClock
from odin_common.db.job_guard import collection_active
from odin_common.db.service_tables import jobs
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import features, units
from sqlalchemy import and_, func, literal, or_, select, tuple_
from sqlalchemy import text as sql_text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.infrastructure.common import enqueue, uuids

Json = dict[str, Any]


class CatalogRepo:
    def __init__(self, engine: AsyncEngine, clock: Clock | None = None) -> None:
        self.engine = engine
        self.clock = clock or SystemClock()

    async def specs(self) -> list[tuple[str, Json]]:
        async with self.engine.connect() as conn:
            rows = (await conn.execute(select(features.c.code, features.c.spec).order_by(features.c.code))).all()
        return [(r.code, r.spec) for r in rows]

    async def features(self) -> list[Json]:
        return await self._features(None)

    async def feature(self, code: str) -> Json | None:
        found = await self._features(code)
        return found[0] if found else None

    async def _features(self, code: str | None) -> list[Json]:
        stmt = select(features).order_by(features.c.code)
        counts_stmt = (
            select(fv.c.feature_code, units.c.level, fv.c.status, func.count())
            .join(units, units.c.id == fv.c.unit_id)
            .group_by(fv.c.feature_code, units.c.level, fv.c.status)
        )
        if code:
            stmt, counts_stmt = stmt.where(features.c.code == code), counts_stmt.where(fv.c.feature_code == code)
        async with self.engine.connect() as conn:
            rows = (await conn.execute(stmt)).all()
            counts = (await conn.execute(counts_stmt)).all()
            levels: dict[str, int] = dict(
                (await conn.execute(select(units.c.level, func.count()).group_by(units.c.level))).all()
            )
        by_feature: dict[tuple[str, str], dict[str, int]] = {}
        for c, level, status, n in counts:
            by_feature.setdefault((c, level), {})[status] = n
        return [_info(r, by_feature, levels) for r in rows]

    async def enqueue_new_feature(self, request_id: str, text: str, hotel_ids: list[str] | None = None) -> None:
        payload: Json = {"request_id": request_id, "text": text}
        if hotel_ids is not None:
            payload["hotel_ids"] = hotel_ids[:5]
        async with self.engine.begin() as conn:
            await conn.execute(sql_text("SELECT pg_advisory_xact_lock(hashtextextended('new_feature_limit', 0))"))
            total = (
                await conn.execute(
                    select(func.count())
                    .select_from(jobs)
                    .where(jobs.c.kind == "new_feature", jobs.c.created_at > self.clock.now() - timedelta(days=1))
                )
            ).scalar_one()
            rejected = total >= 20
            result = (
                {"status": "rejected", "reason": "Дневной лимит новых признаков (20) исчерпан"} if rejected else None
            )
            stmt = insert(jobs).values(
                kind="new_feature",
                payload=payload,
                idempotency_key=f"newfeat:{request_id}",
                priority=10,
                status="done" if rejected else "queued",
                result=result,
            )
            await conn.execute(_retry_creation(stmt, payload, self.clock.now(), rejected))

    async def enqueue_missing(self, pairs: list[tuple[str, str]]) -> None:
        requested_pairs = [(uuids([hid])[0], code) for hid, code in pairs[:20]]
        stmt = (
            select(units.c.id, units.c.level, features.c.code, features.c.spec, features.c.version)
            .select_from(units.join(features, features.c.code.in_(sorted({code for _, code in pairs}))))
            .where(tuple_(units.c.hotel_id, features.c.code).in_(requested_pairs))
            .order_by(units.c.id, features.c.code)
        )
        token = self.clock.now().strftime("search%Y%m%d")
        async with self.engine.begin() as conn:
            targets = [
                r for r in (await conn.execute(stmt)).all() if r.level == unit_level(r.spec.get("level", "hotel"))
            ][:20]
            for r in targets:
                payload = {"unit_id": str(r.id), "feature_code": r.code, "spec_version": r.version, "refresh": token}
                if not await collection_active(conn, payload):
                    key = f"collect:{r.id}:{r.code}:v{r.version}:{token}"
                    await enqueue(conn, "collect", payload, key, 25)

    async def request_job(self, request_id: str) -> Json | None:
        stmt = select(jobs.c.status, jobs.c.result, jobs.c.last_error).where(
            jobs.c.idempotency_key == f"newfeat:{request_id}"
        )
        async with self.engine.connect() as conn:
            r = (await conn.execute(stmt)).first()
        return None if r is None else {"status": r.status, "result": r.result, "last_error": r.last_error}

    async def collect_progress(self, code: str) -> Json:
        stmt = (
            select(jobs.c.status, func.count())
            .where(jobs.c.kind == "collect", jobs.c.payload["feature_code"].astext == code)
            .group_by(jobs.c.status)
        )
        async with self.engine.connect() as conn:
            by_status: dict[str, int] = dict((await conn.execute(stmt)).all())
        return {
            "total": sum(by_status.values()),
            "done": by_status.get("done", 0),
            "failed": by_status.get("failed", 0) + by_status.get("dead", 0),
        }


def _info(r: Any, by_feature: dict[tuple[str, str], dict[str, int]], levels: dict[str, int]) -> Json:
    spec = {**r.spec, "version": r.version, "status": r.status, "created_by": r.created_by}
    level = unit_level(spec.get("level", "hotel"))
    total, counts = levels.get(level, 0), by_feature.get((r.code, level), {})
    known, conflict, stale = (counts.get(s, 0) for s in ("known", "conflict", "stale"))
    return {
        "spec": spec,
        "coverage": {
            "units_total": max(total, known + conflict + stale),
            "known": known,
            "unknown": max(total - known - conflict - stale, 0),
            "conflict": conflict,
            "stale": stale,
        },
    }


def _retry_creation(stmt: Any, payload: Json, now: datetime, rejected: bool) -> Any:
    retryable = or_(
        jobs.c.status.in_(["dead", "failed"]), and_(jobs.c.status == "done", jobs.c.result["status"].astext == "failed")
    )
    return stmt.on_conflict_do_update(
        index_elements=["idempotency_key"],
        set_={
            "status": "queued",
            "attempts": 0,
            "payload": payload,
            "result": None,
            "last_error": None,
            "locked_by": None,
            "locked_at": None,
            "run_after": now,
            "updated_at": now,
        },
        where=and_(retryable, literal(not rejected)),
    )
