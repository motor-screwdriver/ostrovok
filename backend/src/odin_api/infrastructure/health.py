"""Проверки зависимостей для /health и /api/v1/status."""

import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.infrastructure.cache import RedisCache


class Probes:
    def __init__(self, engine: AsyncEngine, cache: RedisCache) -> None:
        self.engine, self.cache = engine, cache

    async def db_ok(self) -> bool:
        try:
            async with asyncio.timeout(2):
                async with self.engine.connect() as conn:
                    await conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    async def redis_ok(self) -> bool:
        return await self.cache.ping()
