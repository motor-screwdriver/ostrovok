"""FeatureSpec — описание признака как данных. JSON Schema в contracts/schemas/FeatureSpec.json
генерируется из этой модели (`make contracts`), контрактный тест проверяет, что они не разошлись."""

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, SerializerFunctionWrapHandler, model_serializer

Level = Literal["region", "area", "hotel", "facade", "floor_band", "room"]
ValueType = Literal["boolean", "number", "integer", "enum", "string"]
Op = Literal["eq", "neq", "lte", "gte", "in"]
Group = Literal[
    "view_light",
    "noise",
    "access",
    "night_family",
    "environment",
    "connectivity",
    "building",
    "hotelier",
    "composite",
]
CODE_PATTERN = r"^[a-z][a-z0-9_]{2,47}$"
# признаки уровней region/area живут на юните отеля — единая таблица для api и агентов
UNIT_LEVEL = {"region": "hotel", "area": "hotel", "hotel": "hotel"}


def unit_level(level: str) -> str:
    """Уровень юнитов, на которых хранится признак заданного уровня."""
    return UNIT_LEVEL.get(level, level)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ValueSchema(_Strict):
    type: ValueType
    unit: str | None = Field(None, description="Единицы: m, min, dB, µg/m3, °C, floors, ...")
    enum_values: list[str] | None = None
    tolerance: float = Field(0, ge=0, description="Допустимое расхождение источников (для чисел)")
    higher_is_better: bool | None = None
    details_schema: dict[str, Any] | None = Field(None, description="JSON Schema для details")


class IfNone(_Strict):
    """Что записать, если инструмент ответил успешно, но value_path пуст (напр. «ничего в радиусе»)."""

    value: bool | int | float | str = Field(description="Значение вместо null, напр. радиус поиска в метрах")
    details: dict[str, Any] = Field(default_factory=dict, description="Доп. details, напр. {beyond_radius: true}")


class ToolHint(_Strict):
    tool: str = Field(description="server.tool из contracts/mcp-tools.yaml, напр. geo.nearest")
    args: dict[str, Any] = Field(default_factory=dict, description="Параметры; {unit_id}, {hotel_id} подставляются")
    value_path: str = Field(description="Путь к скаляру в ответе, напр. result.distance_m")
    details_paths: dict[str, str] = Field(default_factory=dict, description="Поля details из ответа")
    transform: str | None = Field(None, description="Имя детерминированного преобразования, напр. lte:500")
    if_none: IfNone | None = Field(None, description="Замена null из value_path при успешном ответе инструмента")
    note: str | None = None

    @model_serializer(mode="wrap")
    def _drop_empty_if_none(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """Пустой if_none не сериализуем: спецификации в БД не меняются без нужды (иначе version+1 у всех)."""
        data: dict[str, Any] = handler(self)
        if data.get("if_none") is None:
            data.pop("if_none", None)
        return data


class AskHotelier(_Strict):
    template_ru: str
    fields: dict[str, str] = Field(default_factory=dict, description="Поле -> тип/описание для разбора ответа")
    value_field: str = Field(description="Поле разбора, которое становится значением признака")


class QueryHints(_Strict):
    synonyms_ru: list[str] = Field(default_factory=list)
    default_op: Op = "eq"
    default_value: bool | float | str | None = True
    negation_op: Op | None = None


class FeatureSpec(_Strict):
    code: str = Field(pattern=CODE_PATTERN)
    title_ru: str = Field(min_length=2)
    description_ru: str = Field(min_length=10, description="Естественный язык — его читает агент сбора")
    group: Group
    value_schema: ValueSchema
    level: Level
    ttl_days: int = Field(ge=0)
    tool_hints: list[ToolHint] = Field(default_factory=list)
    ask_hotelier: AskHotelier | None = None
    composite_of: list[str] = Field(default_factory=list)
    query: QueryHints = Field(default_factory=QueryHints)
    attention: bool = Field(False, description="Дискомфорт: показываем в «Что стоит знать», даже если не спрашивали")
    status: Literal["stable", "experimental"] = "stable"
    created_by: Literal["seed", "agent", "human"] = "seed"
    version: int = Field(1, ge=1)


def load_catalog(directory: Path) -> list[FeatureSpec]:
    """Читает все catalog/features/*.yaml. Невалидный файл — исключение с именем файла."""
    specs = []
    for path in sorted(directory.glob("*.yaml")):
        try:
            specs.append(FeatureSpec.model_validate(yaml.safe_load(path.read_text(encoding="utf-8"))))
        except Exception as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
    return specs
