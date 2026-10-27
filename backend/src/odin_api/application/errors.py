"""Ошибки приложения. Интерфейс превращает их в объект Error контракта."""


class AppError(Exception):
    code = "internal"

    def __init__(self, message: str, details: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFound(AppError):
    code = "not_found"


class InvalidInput(AppError):
    code = "invalid_input"


class VersionConflict(AppError):
    code = "version_conflict"


class Forbidden(AppError):
    code = "forbidden"


class Unavailable(AppError):
    code = "unavailable"


class CacheUnavailable(Exception):
    """Redis недоступен: вызывающий код добавляет `redis` в degraded и идёт дальше."""
