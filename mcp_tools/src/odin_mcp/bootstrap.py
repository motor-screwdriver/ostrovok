"""Composition root: собирает зависимости из окружения и ASGI-приложение."""

import os
from pathlib import Path
from typing import Any

import httpx
import structlog
from odin_common.catalog import load_catalog
from odin_common.clock import SystemClock
from odin_common.db.session import make_engine
from odin_common.llm import build_llm
from odin_common.settings import CommonSettings
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine
from starlette.applications import Starlette

from odin_mcp.application.ports import Deps
from odin_mcp.application.registry import HANDLERS
from odin_mcp.infrastructure.db.store import PgStore
from odin_mcp.infrastructure.http.cache import PgCache, RedisCache
from odin_mcp.infrastructure.http.client import SourceClient
from odin_mcp.infrastructure.http.limiter import RateLimiter
from odin_mcp.infrastructure.rasters import FileRasters
from odin_mcp.interface.app import build_app

log = structlog.get_logger()
# запросов/с и размер пачки на источник; остальное — 5/5. Публичные API без ключа держим скромно.
LIMITS = {
    "open_meteo": (5.0, 10.0),
    "open_meteo_archive": (1.0, 2.0),
    "open_meteo_marine": (1.0, 2.0),
    "xvpca": (2.0, 4.0),
    "wikidata": (2.0, 4.0),
    "commons": (5.0, 10.0),
    "hotel_site": (1.0, 2.0),
    "openaq": (2.0, 4.0),
    "graphhopper": (50.0, 100.0),
}


def _catalog(path: Path) -> dict[str, Any]:
    try:
        return {f.code: f for f in load_catalog(path / "features")}
    except Exception as exc:  # каталог нужен только text.extract
        log.warning("catalog_unavailable", path=str(path), error=str(exc))
        return {}


def _deps(
    s: CommonSettings, engine: AsyncEngine, redis: Redis, http: httpx.AsyncClient
) -> tuple[Deps, SourceClient, FileRasters]:
    clock = SystemClock(s.clock_offset)
    sources = SourceClient(http, RedisCache(redis), PgCache(engine), RateLimiter(LIMITS, redis), now=clock.now)
    rasters = FileRasters(Path(os.environ.get("DATA_DIR", "../data")) / "demo" / "rasters")
    key_vars = {"openaq": "OPENAQ_API_KEY", "opencellid": "OPENCELLID_API_KEY", "mapillary": "MAPILLARY_CLIENT_TOKEN"}
    store = PgStore(engine)
    deps = Deps(
        store=store,
        feature_loader=store.load_feature_spec,
        rasters=rasters,
        sources=sources,
        llm=build_llm(
            s.llm_mode,
            s.llm_api_key,
            s.cassette_dir,
            s.models,
            provider=s.llm_provider,
            options=s.llm_options,
        ),
        now=clock.now,
        urls={
            "graphhopper": os.environ.get("GRAPHHOPPER_URL", "http://localhost:8989"),
            "otp": os.environ.get("OTP_URL", ""),
        },
        features=_catalog(s.catalog_dir),
        keys={k: os.environ.get(v) or None for k, v in key_vars.items()},
    )
    return deps, sources, rasters


def build() -> Starlette:
    s = CommonSettings()
    engine = make_engine(s.database_url)
    redis = Redis.from_url(s.redis_url, decode_responses=True)
    http = httpx.AsyncClient(follow_redirects=True)
    deps, sources, rasters = _deps(s, engine, redis, http)

    async def ping(url: str) -> str:
        try:
            return "ok" if (await http.get(url, timeout=2.0)).status_code < 400 else "down"
        except httpx.HTTPError:
            return "down"

    async def health() -> dict[str, Any]:
        try:
            redis_ok = bool(await redis.ping())
        except Exception:
            redis_ok = False
        gh, otp = deps.urls["graphhopper"].rstrip("/"), deps.urls["otp"].rstrip("/")
        return {
            "postgres": "ok" if await deps.store.check() else "down",
            "redis": "ok" if redis_ok else "down",
            "graphhopper": await ping(f"{gh}/health"),
            "otp": await ping(f"{otp}/otp/") if otp else "disabled",
            "rasters": "ok" if rasters.available() else "down",
            "circuits": sources.circuit_states(),
        }

    async def close() -> None:
        await http.aclose()
        await redis.aclose()
        await engine.dispose()

    return build_app(deps, HANDLERS, health, close)
