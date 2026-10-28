"""Приложение mcp-tools в процессе: uvicorn на случайном порту, БД odin_test_mcp, синтетические растры."""

import asyncio
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
import uvicorn
from odin_common.catalog import load_catalog
from odin_common.llm.fake import FakeLLM
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import create_async_engine

from odin_mcp.application.ports import Deps
from odin_mcp.application.registry import HANDLERS
from odin_mcp.infrastructure.db.store import PgStore
from odin_mcp.infrastructure.http.cache import PgCache, RedisCache
from odin_mcp.infrastructure.http.client import SourceClient
from odin_mcp.infrastructure.http.limiter import RateLimiter
from odin_mcp.infrastructure.rasters import FileRasters
from odin_mcp.interface.app import build_app
from tests.support import world_db, world_http, world_rasters

CATALOG = Path(__file__).resolve().parents[2] / "catalog" / "features"
NOW = datetime(2026, 10, 24, 12, 0, tzinfo=UTC)


class Server:
    def __init__(self, base: str, deps: Deps, http: httpx.AsyncClient, lat: float, lon: float) -> None:
        self.base, self.deps, self.http, self.lat, self.lon = base, deps, http, lat, lon


@pytest.fixture(scope="session")
async def server(tmp_path_factory: pytest.TempPathFactory) -> AsyncIterator[Server]:
    lat, lon = world_db.hotel_latlon()
    url = await world_db.build_database(lat, lon)
    engine = create_async_engine(url)
    rasters = FileRasters(world_rasters.write_rasters(tmp_path_factory.mktemp("rasters")))
    http = httpx.AsyncClient(transport=httpx.MockTransport(world_http.handler))
    redis = Redis.from_url("redis://localhost:56379/15", decode_responses=True)
    await redis.flushdb()
    sources = SourceClient(http, RedisCache(redis), PgCache(engine), RateLimiter({}, redis), now=lambda: NOW)
    llm = FakeLLM({"extract": {"items": []}})
    deps = Deps(
        store=PgStore(engine),
        rasters=rasters,
        sources=sources,
        llm=llm,
        now=lambda: NOW,
        urls={"graphhopper": "http://gh.test", "otp": "http://otp.test"},
        features={f.code: f for f in load_catalog(CATALOG)},
        keys={"openaq": "k", "opencellid": "k", "mapillary": "k", "openchargemap": "k"},
    )

    async def health() -> dict[str, str]:
        return {"postgres": "ok" if await deps.store.check() else "down"}

    async def close() -> None:
        await engine.dispose()
        await redis.aclose()

    app = build_app(deps, HANDLERS, health, close)
    config = uvicorn.Config(app, host="127.0.0.1", port=0, log_level="warning", lifespan="on")
    uv = uvicorn.Server(config)
    task = asyncio.create_task(uv.serve())
    while not uv.started:
        await asyncio.sleep(0.05)
    port = uv.servers[0].sockets[0].getsockname()[1]
    yield Server(f"http://127.0.0.1:{port}", deps, http, lat, lon)
    uv.should_exit = True
    await task
    await http.aclose()
