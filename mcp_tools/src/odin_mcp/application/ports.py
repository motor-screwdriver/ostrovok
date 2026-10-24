"""Порты: всё, что инструментам нужно снаружи. Реализации — в infrastructure, сборка — в bootstrap."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Protocol

from odin_common.catalog import FeatureSpec
from odin_common.llm import LLMPort

from odin_mcp.domain.model import Envelope, Feature, UnitContext
from odin_mcp.domain.viewshed import Surface

Filter = dict[str, Any]


@dataclass(frozen=True)
class Cached:
    """Ответ внешнего источника: данные, версия (дата ответа), признак «отдано из протухшего кэша»."""

    data: Any
    version: str
    stale: bool = False
    hit: str | None = None  # redis | postgres | None (живой запрос)


class Store(Protocol):
    """SQL по общей БД (PostGIS). Координаты x/y — EPSG:25831."""

    async def unit(self, unit_id: str) -> UnitContext: ...
    async def source_version(self, *sources: str) -> str: ...
    async def features(self, flt: Filter, x: float, y: float, radius_m: float, limit: int = 1) -> list[Feature]: ...
    async def count(self, flt: Filter, x: float, y: float, radius_m: float) -> int: ...
    async def dataset_size(self, flt: Filter) -> int: ...
    async def zone(self, flt: Filter, x: float, y: float) -> tuple[str | None, str | None] | None: ...
    async def noise_facade(
        self, x: float, y: float, layer: str, period: str, max_m: float
    ) -> tuple[float | None, str | None, float] | None: ...
    async def road_context(self, x: float, y: float) -> dict[str, Any]: ...
    async def hotel_tags(self, unit: UnitContext) -> tuple[str | None, dict[str, Any]]: ...
    async def building(self, unit: UnitContext, source: str) -> dict[str, Any] | None: ...
    async def registry(self, unit: UnitContext) -> dict[str, Any] | None: ...
    async def footprint(self, unit: UnitContext) -> list[list[tuple[float, float]]]: ...
    async def major_roads_crossed(self, lonlat: list[tuple[float, float]]) -> list[str]: ...
    async def check(self) -> bool: ...


class Rasters(Protocol):
    """DSM и маска моря. Нет файлов → ToolFailure(source_unavailable)."""

    def surface_at(self, x: float, y: float) -> Surface:
        """Окно растра вокруг точки (блокирующее чтение — звать через asyncio.to_thread)."""
        ...

    def version(self) -> str: ...
    def available(self) -> bool: ...


class Sources(Protocol):
    """Кэширующий клиент внешних HTTP-источников (ретраи, лимиты, брейкер, Redis + source_cache)."""

    async def get_json(
        self,
        source: str,
        url: str,
        params: dict[str, Any] | None = None,
        *,
        ttl_s: float,
        key: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> Cached: ...
    async def get_text(self, source: str, url: str, *, ttl_s: float) -> Cached: ...
    async def post_json(
        self,
        source: str,
        url: str,
        body: dict[str, Any],
        *,
        ttl_s: float,
        key: str | None = None,
        idempotent: bool = False,
    ) -> Cached: ...
    def circuit_states(self) -> dict[str, str]: ...


@dataclass
class Deps:
    store: Store
    rasters: Rasters
    sources: Sources
    llm: LLMPort
    now: Callable[[], datetime]
    keys: dict[str, str | None] = field(default_factory=dict)  # openaq / opencellid / mapillary
    urls: dict[str, str] = field(default_factory=dict)  # graphhopper / otp
    feature_loader: Callable[[str], Awaitable[FeatureSpec | None]] | None = None
    features: dict[str, FeatureSpec] = field(default_factory=dict)  # каталог признаков (для text.extract)


Handler = Callable[[Deps, dict[str, Any]], Awaitable[Envelope]]
