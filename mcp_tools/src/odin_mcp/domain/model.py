"""Общие доменные типы: ответ инструмента (envelope), ошибка домена, контекст юнита."""

from dataclasses import dataclass, field
from typing import Any, Literal

ErrorCode = Literal["invalid_input", "not_found", "out_of_region", "source_unavailable", "rate_limited"]
Method = Literal["geo_compute", "official_dataset", "osm_tag", "text_extract", "hotelier", "composite"]


class ToolFailure(Exception):
    """Ожидаемая ошибка инструмента: уходит клиенту как isError {error: {code, message}}."""

    def __init__(self, code: ErrorCode, message: str) -> None:
        super().__init__(message)
        self.code: ErrorCode = code
        self.message = message

    def to_dict(self) -> dict[str, Any]:
        return {"error": {"code": self.code, "message": self.message}}


@dataclass(frozen=True)
class Envelope:
    result: dict[str, Any]
    source: str
    source_version: str
    method: Method
    evidence: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "result": self.result,
            "source": self.source,
            "source_version": self.source_version,
            "method": self.method,
            "evidence": self.evidence,
        }


@dataclass(frozen=True)
class Facade:
    """Сторона здания: точка-середина фасада (EPSG:25831) и азимут внешней нормали."""

    unit_id: str
    x: float
    y: float
    azimuth: float
    side: str | None


@dataclass(frozen=True)
class UnitContext:
    """Всё, что инструментам нужно знать о цели запроса. Координаты x/y — EPSG:25831."""

    unit_id: str
    hotel_id: str
    level: str
    x: float
    y: float
    lat: float
    lon: float
    floors: tuple[int, ...]  # номера этажей (0 — первый, planta baja)
    facades: tuple[Facade, ...] = ()  # для facade-юнита — он сам, для hotel — все фасады отеля
    synthetic_facades: bool = False  # фасадов в БД нет, взяты 4 стороны от точки отеля
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def facade_side(self) -> str | None:
        return self.facades[0].side if len(self.facades) == 1 else None


def floor_height_m(ground_m: float, floor: int) -> float:
    """Высота глаз наблюдателя: земля + 1.5 м + этаж × 3.2 м."""
    return ground_m + 1.5 + floor * 3.2


@dataclass(frozen=True)
class Feature:
    """Объект слоя (osm / overture / city) рядом с точкой: расстояние по прямой и координаты WGS84."""

    id: str
    name: str | None
    tags: dict[str, Any]
    distance_m: float
    lat: float
    lon: float
    kind: str | None = None
