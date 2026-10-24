import copy
from collections.abc import Callable
from typing import Any

import httpx

from odin_mcp.application.ports import Deps
from odin_mcp.application.registry import HANDLERS
from odin_mcp.infrastructure.http.cache import PgCache, RedisCache
from odin_mcp.infrastructure.http.client import SourceClient
from odin_mcp.infrastructure.http.limiter import RateLimiter


async def run(deps: Deps, name: str, **args: Any) -> dict[str, Any]:
    """Вызывает обработчик напрямую; ToolFailure летит наружу."""
    return (await HANDLERS[name](deps, args)).to_dict()


def with_http(base: Deps, handler: Callable[[httpx.Request], httpx.Response]) -> Deps:
    """Копия зависимостей с другим «внешним миром» и без кэшей (каждый вызов идёт во внешний источник)."""
    deps = copy.copy(base)
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    deps.sources = SourceClient(client, RedisCache(None), PgCache(None), RateLimiter({}), sleep=_no_sleep, now=base.now)
    return deps


async def _no_sleep(_: float) -> None:
    return None


def always(response: httpx.Response | Exception) -> Callable[[httpx.Request], httpx.Response]:
    def handler(_: httpx.Request) -> httpx.Response:
        if isinstance(response, Exception):
            raise response
        return response

    return handler
