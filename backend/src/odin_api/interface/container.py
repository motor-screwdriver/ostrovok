"""Контейнер зависимостей, который bootstrap передаёт приложению."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path

from odin_common.audit import AuditLog

from odin_api.application.catalog import CatalogService
from odin_api.application.hotel_ask import HotelAskService
from odin_api.application.hotelier import HotelierService
from odin_api.application.hotelier_rooms import HotelierRooms
from odin_api.application.hotels import HotelService
from odin_api.application.media import MediaService
from odin_api.application.search import SearchService
from odin_api.application.status import StatusService
from odin_api.infrastructure.ip_geo import IpGeo


@dataclass
class Container:
    search: SearchService
    hotels: HotelService
    ask: HotelAskService
    catalog: CatalogService
    hotelier: HotelierService
    status: StatusService
    openapi_path: Path
    on_close: list[Callable[[], Awaitable[None]]] = field(default_factory=list)
    # Периодический сбор gauge-метрик из БД (None в тестах)
    refresh_db_metrics: Callable[[], Awaitable[None]] | None = None
    # Прокси фото с сайтов отелей (/media/site); None в тестах без БД — маршрут отвечает 404
    media: MediaService | None = None
    # Форма «номера по сторонам» кабинета отельера; None в тестах без БД — маршруты отвечают 404
    rooms: HotelierRooms | None = None
    # Аудит HTTP-запросов /api/ в request_audit; None в тестах без БД
    audit: AuditLog | None = None
    # Геолокация IP посетителей для аудита (client_geo); None в тестах без сети
    geo: IpGeo | None = None
