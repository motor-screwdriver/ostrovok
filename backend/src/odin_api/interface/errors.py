"""Единый формат ошибок: объект Error контракта, никогда не стектрейс."""

from typing import Any

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from odin_common.llm import LLMUnavailable
from sqlalchemy.exc import InterfaceError, OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException

from odin_api.application.errors import AppError, Forbidden, InvalidInput, NotFound, Unavailable, VersionConflict
from odin_api.interface.routes import router

log = structlog.get_logger()
STATUS = {NotFound: 404, InvalidInput: 422, VersionConflict: 409, Unavailable: 503, Forbidden: 403}
CODES = {
    403: "forbidden",
    404: "not_found",
    405: "invalid_input",
    422: "invalid_input",
    409: "version_conflict",
    503: "unavailable",
}


def error_response(
    request: Request, status: int, code: str, message: str, details: dict[str, Any] | None = None
) -> JSONResponse:
    body: dict[str, Any] = {"code": code, "message": message}
    request_id = getattr(request.state, "request_id", None)
    if request_id:
        body["request_id"] = request_id
    if details:
        body["details"] = details
    return JSONResponse({"error": body}, status_code=status)


async def _app_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return error_response(request, STATUS.get(type(exc), 500), exc.code, exc.message, exc.details)


async def _validation(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    errors = [{"loc": [str(p) for p in e.get("loc", ())], "message": str(e.get("msg", ""))} for e in exc.errors()]
    return error_response(request, 422, "invalid_input", "Некорректные параметры запроса", {"errors": errors})


async def _http(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    messages = {404: "Такого адреса нет", 405: "Метод не поддерживается"}
    status = 422 if exc.status_code == 400 else exc.status_code  # контракт знает только 422 для плохого ввода
    response = error_response(
        request, status, CODES.get(status, "invalid_input"), messages.get(status, "Запрос не может быть обработан")
    )
    if status == 405:  # Allow обязателен по RFC 9110: все методы пути (GET и POST разнесены по разным маршрутам)
        methods = {m for r in router.routes if r.path_regex.match(request.url.path) for m in r.methods or ()}  # type: ignore[attr-defined]
        response.headers["allow"] = ", ".join(sorted(methods - {"HEAD"}))
    return response


async def _dependency(request: Request, exc: Exception) -> JSONResponse:
    log.error("dependency_unavailable", error=type(exc).__name__)
    return error_response(request, 503, "unavailable", "Сервис временно недоступен: не отвечает хранилище данных")


async def unexpected(request: Request, exc: Exception) -> JSONResponse:
    log.error("unhandled_error", error=type(exc).__name__, path=request.url.path, exc_info=exc)
    return error_response(request, 500, "internal", "Внутренняя ошибка сервиса. Мы уже смотрим в логи.")


async def _llm_unavailable(request: Request, exc: Exception) -> JSONResponse:
    log.warning("llm_required_unavailable", reason=str(exc))
    message = "LLM временно недоступна. Фолбэк отключён."
    if "дневной лимит бесплатных моделей" in str(exc):
        message = "Исчерпан дневной лимит бесплатных моделей OpenRouter. Попробуйте после обновления квоты."
    details = {"reason": "llm_daily_limit"} if "дневной лимит бесплатных моделей" in str(exc) else None
    return error_response(request, 503, "unavailable", message, details)


def install(app: FastAPI) -> None:
    app.add_exception_handler(LLMUnavailable, _llm_unavailable)
    app.add_exception_handler(AppError, _app_error)
    app.add_exception_handler(RequestValidationError, _validation)
    app.add_exception_handler(StarletteHTTPException, _http)
    for exc_type in (OperationalError, InterfaceError, ConnectionError, OSError, TimeoutError):
        app.add_exception_handler(exc_type, _dependency)
