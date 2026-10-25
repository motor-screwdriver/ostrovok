"""Общий HTTP-слой внешних источников: таймауты, ретраи, лимитер, брейкер, кэш Redis + source_cache.

Ретраи (tenacity) — только для идемпотентных запросов и только на 429/5xx/таймаут/сетевую ошибку;
с учётом Retry-After и с джиттером. 400/404 не повторяются. Источник лёг и в source_cache есть запись —
отдаём её даже протухшую (Cached.stale=True → evidence.stale_cache). User-Agent — с URL проекта (политика Wikimedia).
"""

import asyncio
import contextlib
import hashlib
import json
import random
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any

import httpx
import structlog
from tenacity import AsyncRetrying, RetryCallState, retry_if_exception_type, stop_after_attempt

from odin_mcp.application.ports import Cached
from odin_mcp.domain.breaker import CircuitBreaker
from odin_mcp.domain.model import ErrorCode, ToolFailure
from odin_mcp.infrastructure.http.cache import PgCache, RedisCache
from odin_mcp.infrastructure.http.limiter import RateLimiter
from odin_mcp.infrastructure.http.metrics import CACHE_HITS, CIRCUIT_STATE, SOURCE_LATENCY, SOURCE_REQUESTS

log = structlog.get_logger()
USER_AGENT = "OdinStepHackathonBot/0.1 (hackathon prototype; https://github.com/ostrovok-hackathon-2026/sys-i-sos)"
_STATE_CODE = {"closed": 0, "half_open": 1, "open": 2}
MAX_BACKOFF_S = 30.0


@dataclass(frozen=True)
class Policy:
    timeout_s: float = 10.0
    attempts: int = 3
    breaker_threshold: int = 5
    breaker_reset_s: float = 30.0


class _Retryable(Exception):
    def __init__(self, status: str, retry_after: float | None = None) -> None:
        super().__init__(status)
        self.status, self.retry_after = status, retry_after


@dataclass(frozen=True)
class _Req:
    source: str
    method: str
    url: str
    params: dict[str, Any] | None = None
    body: dict[str, Any] | None = None
    text: bool = False
    idempotent: bool = False  # ponytail: ретраим только GET и помеченные POST-чтения (GraphQL)
    headers: dict[str, str] | None = None  # не входят в ключ кэша (там бывают API-ключи)

    def digest(self) -> str:
        raw = json.dumps([self.method, self.url, self.params, self.body, self.text], sort_keys=True, default=str)
        return hashlib.sha256(raw.encode()).hexdigest()[:32]


def retry_after_s(value: str | None, now: datetime) -> float | None:
    """Retry-After: секунды или HTTP-дата. Мусор → None."""
    if not value:
        return None
    if value.strip().isdigit():
        return float(value)
    try:
        return max(0.0, (parsedate_to_datetime(value) - now).total_seconds())
    except (TypeError, ValueError):
        return None


class SourceClient:
    def __init__(
        self,
        http: httpx.AsyncClient,
        redis: RedisCache,
        pg: PgCache,
        limiter: RateLimiter,
        *,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
        monotonic: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        policies: dict[str, Policy] | None = None,
        max_limiter_wait_s: float = 5.0,
    ) -> None:
        self.http, self.redis, self.pg, self.limiter = http, redis, pg, limiter
        self.now, self.monotonic, self.sleep = now, monotonic, sleep
        self.policies, self.max_limiter_wait_s = policies or {}, max_limiter_wait_s
        self._breakers: dict[str, CircuitBreaker] = {}
        self._locks: dict[tuple[str, str], asyncio.Lock] = {}

    # ---- публичный порт application.Sources ----
    async def get_json(
        self,
        source: str,
        url: str,
        params: dict[str, Any] | None = None,
        *,
        ttl_s: float,
        key: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> Cached:
        return await self._cached(_Req(source, "GET", url, params, headers=headers), ttl_s, key)

    async def get_text(self, source: str, url: str, *, ttl_s: float) -> Cached:
        return await self._cached(_Req(source, "GET", url, text=True), ttl_s, None)

    async def post_json(
        self,
        source: str,
        url: str,
        body: dict[str, Any],
        *,
        ttl_s: float,
        key: str | None = None,
        idempotent: bool = False,
    ) -> Cached:
        return await self._cached(_Req(source, "POST", url, body=body, idempotent=idempotent), ttl_s, key)

    def circuit_states(self) -> dict[str, str]:
        return {s: b.state for s, b in self._breakers.items()}

    # ---- кэш ----
    async def _lookup(self, req: _Req, key: str) -> Cached | None:
        if hot := await self.redis.get(req.source, key):
            CACHE_HITS.labels(req.source, "redis").inc()
            return Cached(hot[0], hot[1], hit="redis")
        row = await self.pg.get(req.source, key)
        left = (row.expires_at - self.now()).total_seconds() if row else 0.0
        if row and left > 0:
            CACHE_HITS.labels(req.source, "postgres").inc()
            await self.redis.put(req.source, key, row.response, row.version, left)
            return Cached(row.response, row.version, hit="postgres")
        return None

    async def _cached(self, req: _Req, ttl_s: float, key: str | None) -> Cached:
        key = key or req.digest()
        if hit := await self._lookup(req, key):
            return hit
        lock = self._locks.setdefault((req.source, key), asyncio.Lock())
        async with lock:  # два одинаковых запроса одновременно → один внешний вызов
            try:
                if hit := await self._lookup(req, key):
                    return hit
                return await self._load(req, key, ttl_s)
            finally:
                self._locks.pop((req.source, key), None)

    async def _load(self, req: _Req, key: str, ttl_s: float) -> Cached:
        try:
            data, version = await self._request(req)
        except ToolFailure as failure:
            stale = None if failure.code in ("not_found", "invalid_input") else await self.pg.get(req.source, key)
            if stale is None:
                raise
            CACHE_HITS.labels(req.source, "stale").inc()
            log.warning("serving_stale_cache", source=req.source, reason=failure.message)
            return Cached(stale.response, stale.version, stale=True, hit="stale")
        await self.redis.put(req.source, key, data, version, ttl_s)
        await self.pg.put(req.source, key, data, version, self.now(), ttl_s)
        return Cached(data, version)

    # ---- запрос ----
    def _breaker(self, source: str) -> CircuitBreaker:
        if source not in self._breakers:
            p = self.policies.get(source, Policy())
            self._breakers[source] = CircuitBreaker(p.breaker_threshold, p.breaker_reset_s, self.monotonic)
        return self._breakers[source]

    def _backoff(self, state: RetryCallState) -> float:
        exc = state.outcome.exception() if state.outcome else None
        if isinstance(exc, _Retryable) and exc.retry_after is not None:
            return min(exc.retry_after, MAX_BACKOFF_S)
        return float(min(MAX_BACKOFF_S, 0.5 * 2 ** (state.attempt_number - 1)) * (0.5 + random.random() / 2))

    async def _request(self, req: _Req) -> tuple[Any, str]:
        breaker, policy = self._breaker(req.source), self.policies.get(req.source, Policy())
        if not breaker.allow():
            SOURCE_REQUESTS.labels(req.source, "breaker_open").inc()
            CIRCUIT_STATE.labels(req.source).set(2)
            raise ToolFailure("source_unavailable", f"{req.source}: брейкер открыт, источник временно отключён")
        idempotent = req.method == "GET" or req.idempotent  # POST по умолчанию не повторяем: мог выполниться
        retrying = AsyncRetrying(
            stop=stop_after_attempt(policy.attempts if idempotent else 1),
            wait=self._backoff,
            retry=retry_if_exception_type(_Retryable),
            sleep=self.sleep,
            reraise=True,
        )
        try:
            result: tuple[Any, str] = await retrying(self._attempt, req, policy)
        except _Retryable as exc:
            breaker.record_failure()
            CIRCUIT_STATE.labels(req.source).set(_STATE_CODE[breaker.state])
            code: ErrorCode = "rate_limited" if exc.status == "429" else "source_unavailable"
            raise ToolFailure(code, f"{req.source}: {exc.status}") from exc
        breaker.record_success()
        CIRCUIT_STATE.labels(req.source).set(0)
        return result

    async def _attempt(self, req: _Req, policy: Policy) -> tuple[Any, str]:
        wait = await self.limiter.acquire(req.source)
        if wait > self.max_limiter_wait_s:
            SOURCE_REQUESTS.labels(req.source, "rate_limited_local").inc()
            raise ToolFailure("rate_limited", f"{req.source}: локальный лимит запросов исчерпан")
        if wait > 0:
            await self.sleep(wait)
        started = time.perf_counter()
        try:
            resp = await self.http.request(
                req.method,
                req.url,
                params=req.params,
                json=req.body,
                timeout=policy.timeout_s,
                headers={"User-Agent": USER_AGENT, **(req.headers or {})},
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            SOURCE_REQUESTS.labels(
                req.source, "timeout" if isinstance(exc, httpx.TimeoutException) else "network"
            ).inc()
            raise _Retryable(type(exc).__name__) from exc
        finally:
            SOURCE_LATENCY.labels(req.source).observe(time.perf_counter() - started)
        return self._parse(req, resp)

    def _parse(self, req: _Req, resp: httpx.Response) -> tuple[Any, str]:
        code = resp.status_code
        SOURCE_REQUESTS.labels(req.source, f"{code // 100}xx").inc()
        if code == 429 or code >= 500:
            raise _Retryable(str(code), retry_after_s(resp.headers.get("Retry-After"), self.now()))
        if code == 404:
            raise ToolFailure("not_found", f"{req.source}: 404")
        if code >= 400:
            raise ToolFailure("source_unavailable", f"{req.source}: HTTP {code}")
        version = self.now().date().isoformat()
        if date := resp.headers.get("Date"):
            with contextlib.suppress(TypeError, ValueError):
                version = parsedate_to_datetime(date).date().isoformat()
        try:
            return ({"text": resp.text, "url": str(resp.url)} if req.text else resp.json()), version
        except ValueError as exc:
            raise ToolFailure("source_unavailable", f"{req.source}: ответ не JSON") from exc
