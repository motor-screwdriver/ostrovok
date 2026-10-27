"""Модели онлайн-поиска: условие запроса, разобранный запрос, запись каталога для QU, значение юнита."""

from dataclasses import dataclass, field
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Op = Literal["eq", "neq", "lte", "gte", "in"]
Scalar = bool | int | float | str | None
MatchStatus = Literal["match", "mismatch", "unknown", "conflict"]


class Condition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature_code: str
    op: Op
    value: Scalar = None
    detail: str | None = None
    values: list[str] | None = None
    source_text: str | None = None
    hard: bool = False
    group: str | None = None  # «бассейн или завтрак»: условия одной группы — достаточно любого

    def key(self) -> tuple[str, str, str | None, str]:
        return (self.feature_code, self.op, self.detail, repr((self.value, self.values)))


Side = Literal["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


class UnitFilter(BaseModel):
    """Ограничение на юниты (фасады) для признаков уровня фасада: «с 5 этажа, западная сторона»."""

    model_config = ConfigDict(extra="forbid")

    floor_from: int | None = None  # юнит должен давать этаж не ниже этого
    floor_to: int | None = None  # ... и не выше этого
    sides: list[Side] = Field(default_factory=list)  # любая из сторон; пусто — любая
    source_text: str | None = None


class ParsedQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    must: list[Condition] = Field(default_factory=list)
    nice: list[Condition] = Field(default_factory=list)
    location: str | None = None
    unmapped: list[str] = Field(default_factory=list)
    unit_filter: UnitFilter | None = None
    parsed_by: Literal["llm", "cassette", "rules"] = "rules"

    def conditions(self) -> list[tuple[Condition, bool]]:
        return [(c, True) for c in self.must] + [(c, False) for c in self.nice]


@dataclass(frozen=True)
class CatalogEntry:
    """Срез FeatureSpec, нужный Query Understanding и скорингу."""

    code: str
    title: str
    value_type: str = "boolean"
    unit: str | None = None
    level: str = "hotel"
    synonyms: tuple[str, ...] = ()
    default_op: Op = "eq"
    default_value: Scalar = True
    negation_op: Op | None = None
    detail_keys: tuple[str, ...] = ()
    description: str = ""
    group: str = ""
    composite_of: tuple[str, ...] = ()
    attention: bool = False  # возможный дискомфорт: предупреждаем в выдаче, даже если не спрашивали


@dataclass(frozen=True)
class District:
    code: str
    name: str
    aliases: tuple[str, ...] = ()  # русские названия: «Грасия» для Gràcia


@dataclass(frozen=True)
class UnitValue:
    """Итоговое значение признака на одном юните отеля (строка feature_values + юнит)."""

    unit_id: str
    level: str
    label: str
    feature_code: str
    value: Scalar
    details: dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.0
    status: str = "unknown"  # known | unknown | conflict | stale
    observation_ids: tuple[str, ...] = ()
    facade_side: str | None = None
    floor_from: int | None = None
    floor_to: int | None = None


@dataclass(frozen=True)
class Match:
    """Как условие выполнено у отеля (лучший юнит)."""

    feature_code: str
    status: MatchStatus
    required: bool
    confidence: float = 0.0
    value: Scalar = None
    details: dict[str, Any] = field(default_factory=dict)
    unit_id: str | None = None
    unit_label: str | None = None
    observation_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class Candidate:
    hotel_id: str
    name: str
    values: tuple[UnitValue, ...] = ()
    rooms: tuple[UnitValue, ...] = ()  # значения юнитов-номеров: только для сводки «подходят номера …»


@dataclass(frozen=True)
class Ranked:
    hotel_id: str
    name: str
    score: float
    matches: tuple[Match, ...]
    matched_count: int = 0
    total_conditions: int = 0
    independently_verified_count: int = 0
    rooms: dict[str, Any] | None = None  # {rooms: «501–510», count, total} — domain.rooms.room_summary
