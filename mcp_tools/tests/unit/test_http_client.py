"""HTTP-слой на respx и фейковых часах: ретраи, брейкер, лимитер, кэш, устаревшая запись."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest
import respx
from odin_common.clock import FixedClock

from odin_mcp.domain.model import ToolFailure
from odin_mcp.infrastructure.http.cache import PgCache, RedisCache, Row
from odin_mcp.infrastructure.http.client import Policy, SourceClient, retry_after_s
from odin_mcp.infrastructure.http.limiter import RateLimiter, bucket_step

URL = "https://api.test/v1/data"
T0 = datetime(2026, 10, 24, 12, 0, tzinfo=UTC)


class MemRedis:
    def __init__(self) -> None:
        self.kv: dict[str, str] = {}

    async def get(self, k):
        return self.kv.get(k)

    async def set(self, k, v, px=None):
        self.kv[k] = v


class MemPg(PgCache):
    def __init__(self) -> None:
        super().__init__(None)
        self.rows: dict[tuple[str, str], Row] = {}

    async def get(self, source, key):
        return self.rows.get((source, key))

    async def put(self, source, key, data, version, now, ttl_s):
        self.rows[(source, key)] = Row(data, version, now + timedelta(seconds=ttl_s))


class Env:
    def __init__(self, policies=None, limits=None):
        self.clock, self.sleeps, self.mono = FixedClock(T0), [], [0.0]
        self.pg, self.redis = MemPg(), MemRedis()
        self.http = httpx.AsyncClient()

        async def sleep(s):
            self.sleeps.append(s)
            self.mono[0] += s

        limiter = RateLimiter(limits or {}, None, clock=lambda: self.mono[0])
        self.client = SourceClient(
            self.http,
            RedisCache(self.redis),
            self.pg,
            limiter,
            now=self.clock.now,
            monotonic=lambda: self.mono[0],
            sleep=sleep,
            policies=policies,
        )


@pytest.fixture
def env():
    return Env()


async def test_get_json_retries_on_429_and_honours_retry_after(env):
    with respx.mock:
        route = respx.get(URL).mock(
            side_effect=[httpx.Response(429, headers={"Retry-After": "7"}), httpx.Response(200, json={"ok": 1})]
        )
        res = await env.client.get_json("s1", URL, ttl_s=60)
    assert res.data == {"ok": 1}
    assert route.call_count == 2
    assert env.sleeps == [7.0]


@pytest.mark.parametrize("status", [400, 404])
async def test_get_json_client_error_is_not_retried(env, status):
    with respx.mock:
        route = respx.get(URL).mock(return_value=httpx.Response(status))
        with pytest.raises(ToolFailure) as err:
            await env.client.get_json("s2", URL, ttl_s=60)
    assert route.call_count == 1
    assert err.value.code == ("not_found" if status == 404 else "source_unavailable")


async def test_get_json_5xx_exhausts_attempts_then_source_unavailable(env):
    with respx.mock:
        route = respx.get(URL).mock(return_value=httpx.Response(503))
        with pytest.raises(ToolFailure) as err:
            await env.client.get_json("s3", URL, ttl_s=60)
    assert route.call_count == 3
    assert err.value.code == "source_unavailable"


async def test_get_json_timeout_is_retried(env):
    with respx.mock:
        route = respx.get(URL).mock(side_effect=[httpx.ReadTimeout("t"), httpx.Response(200, json={"a": 1})])
        res = await env.client.get_json("s4", URL, ttl_s=60)
    assert res.data == {"a": 1} and route.call_count == 2


async def test_post_json_is_not_retried(env):
    with respx.mock:
        route = respx.post(URL).mock(return_value=httpx.Response(503))
        with pytest.raises(ToolFailure):
            await env.client.post_json("s5", URL, {"q": 1}, ttl_s=60)
    assert route.call_count == 1


async def test_429_exhausted_maps_to_rate_limited(env):
    with respx.mock:
        respx.get(URL).mock(return_value=httpx.Response(429))
        with pytest.raises(ToolFailure) as err:
            await env.client.get_json("s6", URL, ttl_s=60)
    assert err.value.code == "rate_limited"


async def test_breaker_opens_after_failures_then_half_open_then_closes():
    env = Env(policies={"s7": Policy(attempts=1, breaker_threshold=2, breaker_reset_s=30.0)})
    with respx.mock:
        route = respx.get(URL).mock(return_value=httpx.Response(500))
        for _ in range(2):
            with pytest.raises(ToolFailure):
                await env.client.get_json("s7", URL, ttl_s=60, key=f"k{_}")
        assert env.client.circuit_states()["s7"] == "open"
        with pytest.raises(ToolFailure, match="брейкер"):
            await env.client.get_json("s7", URL, ttl_s=60, key="k3")
        assert route.call_count == 2  # открытый брейкер не ходит во внешний источник
        env.mono[0] += 31.0
        assert env.client.circuit_states()["s7"] == "half_open"
        route.mock(return_value=httpx.Response(200, json={"up": True}))
        res = await env.client.get_json("s7", URL, ttl_s=60, key="k4")
    assert res.data == {"up": True}
    assert env.client.circuit_states()["s7"] == "closed"


async def test_identical_requests_make_one_external_call(env):
    import asyncio

    with respx.mock:
        route = respx.get(URL).mock(return_value=httpx.Response(200, json={"v": 1}))
        a, b = await asyncio.gather(
            env.client.get_json("s8", URL, {"q": 1}, ttl_s=60), env.client.get_json("s8", URL, {"q": 1}, ttl_s=60)
        )
        c = await env.client.get_json("s8", URL, {"q": 1}, ttl_s=60)
    assert route.call_count == 1
    assert a.data == b.data == c.data
    assert c.hit == "redis"


async def test_cache_miss_after_ttl_in_postgres_goes_to_network(env):
    with respx.mock:
        route = respx.get(URL).mock(return_value=httpx.Response(200, json={"v": 2}))
        await env.client.get_json("s9", URL, ttl_s=60)
        env.redis.kv.clear()  # горячий кэш пуст
        env.clock.advance(timedelta(seconds=61))  # postgres-запись протухла
        await env.client.get_json("s9", URL, ttl_s=60)
    assert route.call_count == 2


async def test_postgres_fresh_entry_serves_without_network(env):
    with respx.mock:
        route = respx.get(URL).mock(return_value=httpx.Response(200, json={"v": 3}))
        await env.client.get_json("s10", URL, ttl_s=3600)
        env.redis.kv.clear()
        res = await env.client.get_json("s10", URL, ttl_s=3600)
    assert route.call_count == 1 and res.hit == "postgres" and not res.stale


async def test_source_down_serves_expired_entry_as_stale(env):
    with respx.mock:
        respx.get(URL).mock(
            side_effect=[
                httpx.Response(200, json={"v": 4}),
                httpx.Response(500),
                httpx.Response(500),
                httpx.Response(500),
            ]
        )
        await env.client.get_json("s11", URL, ttl_s=60)
        env.redis.kv.clear()
        env.clock.advance(timedelta(days=2))
        res = await env.client.get_json("s11", URL, ttl_s=60)
    assert res.data == {"v": 4} and res.stale


async def test_not_found_does_not_fall_back_to_stale(env):
    with respx.mock:
        respx.get(URL).mock(side_effect=[httpx.Response(200, json={"v": 5}), httpx.Response(404)])
        await env.client.get_json("s12", URL, ttl_s=60)
        env.redis.kv.clear()
        env.clock.advance(timedelta(days=2))
        with pytest.raises(ToolFailure) as err:
            await env.client.get_json("s12", URL, ttl_s=60)
    assert err.value.code == "not_found"


async def test_local_rate_limit_waits_and_never_exceeds_rate():
    env = Env(limits={"s13": (2.0, 2.0)})  # 2 запроса/с, пачка 2
    with respx.mock:
        respx.get(URL).mock(return_value=httpx.Response(200, json={}))
        for i in range(6):
            await env.client.get_json("s13", URL, ttl_s=0, key=f"k{i}")
    # 6 запросов при пачке 2 и 2/с — не быстрее чем за (6-2)/2 = 2 секунды виртуального времени
    assert env.mono[0] >= 2.0 - 1e-6


async def test_local_rate_limit_too_long_wait_is_rate_limited():
    env = Env(limits={"s14": (0.01, 1.0)})
    with respx.mock:
        respx.get(URL).mock(return_value=httpx.Response(200, json={}))
        await env.client.get_json("s14", URL, ttl_s=0, key="a")
        with pytest.raises(ToolFailure) as err:
            await env.client.get_json("s14", URL, ttl_s=0, key="b")
    assert err.value.code == "rate_limited"


def test_bucket_step_refills_and_caps_at_burst():
    assert bucket_step(0.0, 0.0, 10.0, rate=1.0, burst=3.0) == (2.0, 0.0)
    assert bucket_step(0.0, 0.0, 0.0, rate=2.0, burst=3.0) == (0.0, 0.5)
    assert bucket_step(0.0, 5.0, 0.0, rate=1.0, burst=3.0)[1] == 6.0  # ts в будущем: ждём резерв + свой токен


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("5", 5.0),
        (None, None),
        ("мусор", None),
        ("Fri, 24 Oct 2026 12:00:30 GMT", 30.0),
        ("Fri, 24 Oct 2026 11:00:00 GMT", 0.0),
    ],
)
def test_retry_after_parses_seconds_and_http_date(value, expected):
    assert retry_after_s(value, T0) == expected
