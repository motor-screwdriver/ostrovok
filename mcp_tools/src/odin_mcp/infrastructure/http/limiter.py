"""Токен-бакет на источник. Redis (Lua, атомарно между процессами) или память, если Redis недоступен."""

import time
from collections.abc import Callable
from typing import Any

import structlog

log = structlog.get_logger()

# KEYS[1] — ключ; ARGV: now, rate (токенов/с), burst. Возвращает «сколько секунд ждать» (0 — токен выдан).
_LUA = """
local s = redis.call('HMGET', KEYS[1], 'tokens', 'ts')
local now, rate, burst = tonumber(ARGV[1]), tonumber(ARGV[2]), tonumber(ARGV[3])
local tokens = tonumber(s[1]) or burst
local ts = tonumber(s[2]) or now
tokens = math.min(burst, tokens + math.max(0, now - ts) * rate)
local wait = math.max(0, ts - now)
if tokens >= 1 then tokens = tokens - 1 else wait = wait + (1 - tokens) / rate; tokens = 0 end
redis.call('HSET', KEYS[1], 'tokens', tokens, 'ts', now + wait)
redis.call('EXPIRE', KEYS[1], 3600)
return tostring(wait)
"""


def bucket_step(tokens: float, ts: float, now: float, rate: float, burst: float) -> tuple[float, float]:
    """(новые токены, ожидание в секундах). ts в будущем — токен уже зарезервирован под ожидание."""
    tokens = min(burst, tokens + max(0.0, now - ts) * rate)
    wait = max(0.0, ts - now)
    return (tokens - 1.0, wait) if tokens >= 1.0 else (0.0, wait + (1.0 - tokens) / rate)


class RateLimiter:
    """acquire(source) → секунды ожидания до выдачи токена (0 — можно сразу). Токен резервируется."""

    def __init__(
        self, limits: dict[str, tuple[float, float]], redis: Any | None = None, clock: Callable[[], float] = time.time
    ) -> None:
        self.limits, self.redis, self.clock = limits, redis, clock
        self._mem: dict[str, tuple[float, float]] = {}

    async def acquire(self, source: str) -> float:
        rate, burst = self.limits.get(source, (10.0, 10.0))
        now = self.clock()
        if self.redis is not None:
            try:
                return float(await self.redis.eval(_LUA, 1, f"odin:rl:{source}", now, rate, burst))
            except Exception as exc:  # Redis недоступен — лимитируем локально, не роняем запрос
                log.warning("limiter_redis_down", source=source, error=type(exc).__name__)
        tokens, ts = self._mem.get(source, (burst, now))
        tokens, wait = bucket_step(tokens, ts, now, rate, burst)
        self._mem[source] = (tokens, now + wait)  # при ожидании токен занят до момента выдачи
        return wait
