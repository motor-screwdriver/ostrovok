"""Redis-кэш разбора запросов. Любая ошибка Redis → CacheUnavailable (поиск идёт дальше без кэша)."""

import redis.asyncio as aioredis
import structlog
from redis.exceptions import RedisError

from odin_api.application.errors import CacheUnavailable

log = structlog.get_logger()


class RedisCache:
    def __init__(self, url: str) -> None:
        self.client = aioredis.from_url(url, socket_connect_timeout=0.5, socket_timeout=0.5, decode_responses=True)

    async def get(self, key: str) -> str | None:
        try:
            value = await self.client.get(key)
        except (RedisError, OSError, TimeoutError) as exc:
            log.warning("redis_unavailable", op="get", error=type(exc).__name__)
            raise CacheUnavailable from exc
        return value if isinstance(value, str) else None

    async def set(self, key: str, value: str, ttl_s: int) -> None:
        try:
            await self.client.set(key, value, ex=ttl_s)
        except (RedisError, OSError, TimeoutError) as exc:
            log.warning("redis_unavailable", op="set", error=type(exc).__name__)
            raise CacheUnavailable from exc

    async def ping(self) -> bool:
        try:
            return bool(await self.client.ping())
        except (RedisError, OSError, TimeoutError):
            return False

    async def close(self) -> None:
        await self.client.aclose()
