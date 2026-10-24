"""ASGI-приложение: 8 MCP-серверов на /<server>/mcp, GET /health, GET /metrics."""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import AsyncExitStack, asynccontextmanager
from typing import Any

from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import BaseRoute, Mount, Route

from odin_mcp.application.ports import Deps, Handler
from odin_mcp.interface.contract import load_contract
from odin_mcp.interface.server import build_server

HealthFn = Callable[[], Awaitable[dict[str, Any]]]


def build_app(
    deps: Deps, handlers: dict[str, Handler], health: HealthFn, on_close: Callable[[], Awaitable[None]]
) -> Starlette:
    servers = {name: build_server(name, spec, handlers, deps) for name, spec in load_contract()["servers"].items()}
    apps = {name: mcp.streamable_http_app() for name, mcp in servers.items()}  # создаёт session manager каждого

    @asynccontextmanager
    async def lifespan(_: Starlette) -> AsyncIterator[None]:
        async with AsyncExitStack() as stack:
            for mcp in servers.values():
                await stack.enter_async_context(mcp.session_manager.run())
            try:
                yield
            finally:
                await on_close()

    async def health_route(_: Request) -> Response:
        deps_status = await health()
        ok = all(v in ("ok", "disabled") for v in deps_status.values() if isinstance(v, str))
        body = {
            "status": "ok" if ok else "degraded",
            "servers": dict.fromkeys(servers, "ok"),
            "dependencies": deps_status,
        }
        return JSONResponse(body)  # 200 даже при degraded: часть инструментов (без растров/GraphHopper) работает

    async def metrics_route(_: Request) -> Response:
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    routes: list[BaseRoute] = [Route("/health", health_route), Route("/metrics", metrics_route)]
    routes += [Mount(f"/{name}", app=app) for name, app in apps.items()]
    return Starlette(routes=routes, lifespan=lifespan)
