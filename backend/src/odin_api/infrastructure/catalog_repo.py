"""Каталог признаков с покрытием и очередь задач нового признака."""

from typing import Any

from odin_common.catalog import unit_level
from odin_common.db.service_tables import jobs
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import features, units
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.infrastructure.common import enqueue

Json = dict[str, Any]


class CatalogRepo:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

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

    async def enqueue_new_feature(self, request_id: str, text: str) -> None:
        async with self.engine.begin() as conn:
            await enqueue(conn, "new_feature", {"request_id": request_id, "text": text}, f"newfeat:{request_id}", 10)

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
