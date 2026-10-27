"""FastAPI-приложение: middleware (request_id, метрики), обработчики ошибок, /docs по контракту."""

import asyncio
import contextlib
import time
import uuid
from collections.abc import AsyncIterator
from typing import Any

import structlog
import yaml
from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram

from odin_api.application.metrics import FEATURE_COVERAGE, FEATURE_VALUES
from odin_api.interface import errors
from odin_api.interface.container import Container
from odin_api.interface.routes import router

log = structlog.get_logger()
HTTP_REQUESTS = Counter("odin_http_requests_total", "HTTP-запросы", ["method", "route", "status"])
HTTP_LATENCY = Histogram("odin_http_request_seconds", "Время обработки HTTP-запроса", ["route"])
QUALITY_PERIOD_S = 30.0


async def refresh_quality_metrics(c: Container) -> None:
    if c.refresh_db_metrics:
        await c.refresh_db_metrics()
    for info in await c.catalog.features():
        code, cov = info["spec"]["code"], info["coverage"]
        for status in ("known", "unknown", "conflict", "stale"):
            FEATURE_VALUES.labels(code, status).set(cov[status])
        FEATURE_COVERAGE.labels(code).set(cov["known"] / cov["units_total"] if cov["units_total"] else 0)


async def _quality_loop(c: Container) -> None:
    while True:
        try:
            await refresh_quality_metrics(c)
        except Exception as exc:
            log.warning("quality_metrics_failed", error=type(exc).__name__)
        await asyncio.sleep(QUALITY_PERIOD_S)


def build_app(c: Container, *, quality_metrics: bool = True) -> FastAPI:
    @contextlib.asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        task = asyncio.create_task(_quality_loop(c)) if quality_metrics else None
        yield
        if task:
            task.cancel()
        for close in c.on_close:
            await close()

    app = FastAPI(title="О!дин шаг API", version="1.0.0", lifespan=lifespan)
    app.state.container = c
    app.openapi = lambda: _contract(c)  # type: ignore[method-assign]
    app.middleware("http")(_request_context)
    errors.install(app)
    app.include_router(router)
    return app


def _contract(c: Container) -> dict[str, Any]:
    """Swagger показывает ровно контракт: contracts/openapi.yaml — источник правды."""
    spec: dict[str, Any] = yaml.safe_load(c.openapi_path.read_text(encoding="utf-8"))
    return spec


async def _request_context(request: Request, call_next: Any) -> Response:
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
    request.state.request_id = request_id[:64]
    # Кто вызвал: Caddy перезаписывает X-Forwarded-For адресом клиента — первый элемент и есть внешний IP
    forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    caller = {
        "client_ip": forwarded or (request.client.host if request.client else None),
        "user_agent": request.headers.get("user-agent", "")[:300],
        "route": request.url.path[:200],
    }
    structlog.contextvars.bind_contextvars(request_id=request.state.request_id, **caller)
    audited = request.url.path.startswith("/api/")
    body = (await request.body()).decode("utf-8", "replace") if audited else ""
    started = time.perf_counter()
    try:
        response: Response = await call_next(request)
    except Exception as exc:
        response = await errors.unexpected(request, exc)
    finally:
        structlog.contextvars.unbind_contextvars("request_id", *caller)
    elapsed = time.perf_counter() - started
    route = getattr(request.scope.get("route"), "path", "unmatched")
    HTTP_REQUESTS.labels(request.method, route, str(response.status_code)).inc()
    HTTP_LATENCY.labels(route).observe(elapsed)
    if audited:
        _audit(request, caller, body, response.status_code, elapsed)
    response.headers["x-request-id"] = request.state.request_id
    log.info("request", method=request.method, path=request.url.path, status=response.status_code,
             ms=round(elapsed * 1000, 1), request_id=request.state.request_id)  # fmt: skip
    return response


def _audit(request: Request, caller: dict[str, Any], body: str, status: int, elapsed: float) -> None:
    container = request.app.state.container
    if container.geo:
        container.geo.remember(caller["client_ip"])
    if audit := container.audit:
        audit.record(
            **caller | {"route": getattr(request.scope.get("route"), "path", "unmatched")},
            request_id=request.state.request_id,
            method=request.method,
            path=request.url.path,
            query=request.url.query or None,
            body=body or None,
            accept_language=request.headers.get("accept-language"),
            referer=request.headers.get("referer"),
            status=status,
            latency_ms=round(elapsed * 1000, 1),
        )
