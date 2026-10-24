"""Кэш-слои на настоящих Redis и Postgres source_cache, лимитер на Lua в Redis."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest
from redis.asyncio import Redis

from odin_mcp.domain.model import ToolFailure
from odin_mcp.infrastructure.http.cache import PgCache, RedisCache
from odin_mcp.infrastructure.http.client import SourceClient
from odin_mcp.infrastructure.http.limiter import RateLimiter

URL = "https://cache.test/data"
T0 = datetime(2026, 10, 24, 12, 0, tzinfo=UTC)


@pytest.fixture
async def redis():
    r = Redis.from_url("redis://localhost:56379/14", decode_responses=True)
    await r.flushdb()
    yield r
    await r.aclose()


class World:
    """Внешний мир со счётчиком запросов и управляемым временем."""

    def __init__(self, engine, redis) -> None:
        self.calls, self.down, self.now, self.mono = 0, False, T0, [0.0]

        def handler(request: httpx.Request) -> httpx.Response:
            self.calls += 1
            return httpx.Response(503) if self.down else httpx.Response(200, json={"n": self.calls})

        async def sleep(s: float) -> None:
            self.mono[0] += s

        self.client = SourceClient(
            httpx.AsyncClient(transport=httpx.MockTransport(handler)),
            RedisCache(redis),
            PgCache(engine),
            RateLimiter({}, redis, clock=lambda: self.mono[0]),
            now=lambda: self.now,
            sleep=sleep,
        )


@pytest.fixture
def world(server, redis):
    return World(server.deps.store.engine, redis)


async def test_second_identical_request_is_served_from_redis(world):
    a = await world.client.get_json("it1", URL, {"q": 1}, ttl_s=60)
    b = await world.client.get_json("it1", URL, {"q": 1}, ttl_s=60)

    assert world.calls == 1 and a.data == b.data and b.hit == "redis"


async def test_after_redis_ttl_postgres_serves_and_rewarms_redis(world, redis):
    await world.client.get_json("it2", URL, ttl_s=3600)
    await redis.flushdb()  # горячий кэш потерян (рестарт Redis)

    b = await world.client.get_json("it2", URL, ttl_s=3600)
    c = await world.client.get_json("it2", URL, ttl_s=3600)

    assert world.calls == 1 and b.hit == "postgres" and c.hit == "redis"


async def test_expired_entry_refetches_and_updates_source_cache(world, redis):
    await world.client.get_json("it3", URL, ttl_s=60)
    await redis.flushdb()
    world.now += timedelta(seconds=61)

    fresh = await world.client.get_json("it3", URL, ttl_s=60)

    assert world.calls == 2 and fresh.data == {"n": 2} and not fresh.stale


async def test_source_down_serves_expired_postgres_entry_as_stale(world, redis):
    await world.client.get_json("it4", URL, ttl_s=60)
    await redis.flushdb()
    world.now += timedelta(days=30)
    world.down = True

    r = await world.client.get_json("it4", URL, ttl_s=60)

    assert r.stale and r.data == {"n": 1} and r.hit == "stale"


async def test_source_down_and_no_cache_raises(world):
    world.down = True

    with pytest.raises(ToolFailure) as err:
        await world.client.get_json("it5", URL, ttl_s=60)

    assert err.value.code == "source_unavailable"


async def test_stale_cache_flag_reaches_tool_evidence(server, redis):
    from sqlalchemy import text

    from tests.support.helpers import run
    from tests.support.world_db import UNIT_HOTEL

    engine = server.deps.store.engine
    w = World(engine, redis)
    deps = server.deps.__class__(**{**server.deps.__dict__, "sources": w.client})
    try:
        await run(deps, "env.bathing_water", unit_id=UNIT_HOTEL)
        await redis.flushdb()
        w.now += timedelta(days=400)
        w.down = True

        r = await run(deps, "env.bathing_water", unit_id=UNIT_HOTEL)
    finally:  # не оставляем «чужой» ответ в общем source_cache для остальных тестов сессии
        async with engine.begin() as conn:
            await conn.execute(text("DELETE FROM source_cache WHERE source = 'eea_bathing'"))

    assert r["evidence"]["stale_cache"] is True


async def test_redis_limiter_blocks_over_limit_and_refills_with_time(redis):
    t = [1000.0]
    rl = RateLimiter({"s": (2.0, 2.0)}, redis, clock=lambda: t[0])

    waits = [await rl.acquire("s") for _ in range(4)]
    t[0] += 1.0
    after = await rl.acquire("s")

    assert waits[:2] == [0.0, 0.0] and waits[2] == pytest.approx(0.5) and waits[3] == pytest.approx(1.0)
    assert after == pytest.approx(
        0.5
    )  # очередь зарезервирована до t+1.0; за секунду ожидания токен «погашен» 4-м запросом


async def test_limiter_falls_back_to_memory_when_redis_is_down():
    broken = Redis.from_url("redis://localhost:1/0")
    rl = RateLimiter({"s": (1.0, 1.0)}, broken, clock=lambda: 5.0)

    first, second = await rl.acquire("s"), await rl.acquire("s")

    assert first == 0.0 and second == pytest.approx(1.0)
