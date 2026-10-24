"""Двухслойный кэш: Redis (горячий, TTL) и Postgres source_cache (долговечный, идёт в демо-дамп)."""

import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

import structlog
from odin_common.db.service_tables import source_cache
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncEngine

log = structlog.get_logger()


@dataclass(frozen=True)
class Row:
    response: Any
    version: str
    expires_at: datetime


class RedisCache:
    def __init__(self, redis: Any | None) -> None:
        self.redis = redis

    async def get(self, source: str, key: str) -> tuple[Any, str] | None:
        if self.redis is None:
            return None
        try:
            raw = await self.redis.get(f"odin:sc:{source}:{key}")
            if not raw:
                return None
            data, version = json.loads(raw)
            return data, str(version)
        except Exception as exc:
            log.warning("cache_redis_down", source=source, error=type(exc).__name__)
            return None

    async def put(self, source: str, key: str, data: Any, version: str, ttl_s: float) -> None:
        if self.redis is None or ttl_s <= 0:
            return
        try:
            await self.redis.set(
                f"odin:sc:{source}:{key}", json.dumps([data, version], ensure_ascii=False), px=int(ttl_s * 1000)
            )
        except Exception as exc:
            log.warning("cache_redis_down", source=source, error=type(exc).__name__)


class PgCache:
    def __init__(self, engine: AsyncEngine | None) -> None:
        self.engine = engine

    async def get(self, source: str, key: str) -> Row | None:
        if self.engine is None:
            return None
        try:
            async with self.engine.connect() as conn:
                r = (
                    await conn.execute(
                        select(source_cache).where(source_cache.c.source == source, source_cache.c.key == key)
                    )
                ).first()
        except Exception as exc:
            log.warning("cache_pg_down", source=source, error=type(exc).__name__)
            return None
        return Row(r.response, r.source_version or "unknown", r.expires_at) if r else None

    async def put(self, source: str, key: str, data: Any, version: str, now: datetime, ttl_s: float) -> None:
        if self.engine is None:
            return
        vals = {
            "source": source,
            "key": key,
            "response": data,
            "source_version": version,
            "fetched_at": now,
            "expires_at": now + timedelta(seconds=ttl_s),
        }
        stmt = insert(source_cache).values(**vals)
        stmt = stmt.on_conflict_do_update(
            index_elements=["source", "key"], set_={k: v for k, v in vals.items() if k not in ("source", "key")}
        )
        try:
            async with self.engine.begin() as conn:
                await conn.execute(stmt)
        except Exception as exc:
            log.warning("cache_pg_down", source=source, error=type(exc).__name__)
