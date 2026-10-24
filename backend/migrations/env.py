"""Alembic: схема из odin_common.db.tables.metadata, URL из DATABASE_URL."""

import asyncio
import os

from alembic import context
from geoalchemy2 import alembic_helpers
from sqlalchemy.ext.asyncio import create_async_engine

from odin_common.db.tables import metadata

URL = os.environ.get("DATABASE_URL", "postgresql+asyncpg://odin:odin@localhost:55432/odin")
# PostGIS создаёт свои таблицы (spatial_ref_sys и т.п.) — не трогаем
IGNORED = {"spatial_ref_sys"}


def include_object(obj, name, type_, reflected, compare_to):  # type: ignore[no-untyped-def]
    if type_ == "table" and name in IGNORED:
        return False
    return alembic_helpers.include_object(obj, name, type_, reflected, compare_to)


def do_run(connection):  # type: ignore[no-untyped-def]
    context.configure(
        connection=connection,
        target_metadata=metadata,
        include_object=include_object,
        process_revision_directives=alembic_helpers.writer,
        render_item=alembic_helpers.render_item,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_online() -> None:
    engine = create_async_engine(URL)
    async with engine.connect() as conn:
        await conn.run_sync(do_run)
    await engine.dispose()


asyncio.run(run_online())
