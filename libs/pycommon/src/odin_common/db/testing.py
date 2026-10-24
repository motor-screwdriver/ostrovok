"""Помощник integration-тестов: отдельная БД на модуль, схема из metadata.

url = await fresh_database("odin_test_agents")   # пересоздаёт БД и схему
"""

import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from odin_common.db import tables as _tables  # noqa: F401  регистрирует все таблицы
from odin_common.db.base import metadata

ADMIN_URL = os.environ.get("TEST_DB_ADMIN_URL", "postgresql+asyncpg://odin:odin@localhost:55432/postgres")


async def fresh_database(name: str) -> str:
    admin = create_async_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
    async with admin.connect() as conn:
        await conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        await conn.execute(text(f'CREATE DATABASE "{name}"'))
    await admin.dispose()
    url = ADMIN_URL.rsplit("/", 1)[0] + f"/{name}"
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS pgcrypto"))
        await conn.run_sync(metadata.create_all)
    await engine.dispose()
    return url
