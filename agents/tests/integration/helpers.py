from datetime import timedelta
from typing import Any

from fakes import make_ctx
from odin_common.catalog import FeatureSpec
from odin_common.db import tables as t
from odin_common.settings import CommonSettings
from sqlalchemy import func, select

from odin_agents.application.dispatch import run_job  # noqa: F401
from odin_agents.bootstrap import App
from odin_agents.infrastructure.queue import JobQueue
from odin_agents.interface.worker import drain_one
from odin_agents.settings import AgentSettings


def make_app(engine, mcp, clock, **kw: Any) -> App:
    ctx = make_ctx(engine, mcp, clock, **kw)
    return App(ctx, engine, JobQueue(engine, "test"), AgentSettings(), CommonSettings())


async def drain(app: App, limit: int = 200) -> int:
    """Выполнить все готовые к запуску задачи (бэкофф не ждём — такие остаются в очереди)."""
    n = 0
    while n < limit and await drain_one(app):
        n += 1
    return n


async def count(engine, table, *cond) -> int:
    async with engine.connect() as conn:
        return (await conn.execute(select(func.count()).select_from(table).where(*cond))).scalar_one()


async def value_row(engine, unit_id: str, code: str):
    async with engine.connect() as conn:
        v = t.feature_values
        return (await conn.execute(select(v).where(v.c.unit_id == unit_id, v.c.feature_code == code))).first()


async def jobs_of(engine, kind: str):
    async with engine.connect() as conn:
        return (await conn.execute(select(t.jobs).where(t.jobs.c.kind == kind).order_by(t.jobs.c.id))).all()


def tweak(spec: FeatureSpec, **fields: Any) -> FeatureSpec:
    return spec.model_copy(update=fields)


def days(n: float) -> timedelta:
    return timedelta(days=n)
