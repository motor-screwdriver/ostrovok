"""Тела запросов. Форма ответов задана контрактом openapi.yaml и собирается в application/infrastructure."""

import math
import re
from datetime import date
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StrictStr, field_validator

# Как pattern в контракте: хотя бы один печатный непробельный символ.
MEANINGFUL = re.compile(r"[^\s\x00-\x1f\x7f]")


def clean_text(value: str) -> str:
    """NUL не хранится ни в text, ни в jsonb: вырезаем молча."""
    return value.replace("\x00", "")


def scalar(value: Any) -> Any:
    """Значение признака. Схема Scalar в контракте не ограничивает тип, поэтому принимаем любой JSON,
    но без NaN/inf и NUL (их не положить в jsonb) — агент отельера сам разберёт нескалярное значение."""
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("число должно быть конечным")
    if isinstance(value, str):
        return clean_text(value)
    if isinstance(value, list):
        return [scalar(v) for v in value]
    if isinstance(value, dict):
        return {clean_text(str(k)): scalar(v) for k, v in value.items()}
    return value


class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: StrictStr = Field(min_length=1, max_length=500)
    limit: StrictInt = Field(15, ge=1, le=15)
    date_from: StrictStr | None = None
    date_to: StrictStr | None = None
    create_missing_features: StrictBool = False  # False: unmapped — только предложение (proposed)

    _text = field_validator("query")(clean_text)

    @field_validator("query")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not MEANINGFUL.search(v):
            raise ValueError("запрос пустой")
        return " ".join(v.split())

    @field_validator("date_from", "date_to")
    @classmethod
    def iso_date(cls, v: str | None) -> str | None:
        if v is not None and not (re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) and date.fromisoformat(v)):
            raise ValueError("дата в формате ГГГГ-ММ-ДД")
        return v


class NewFeatureRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: StrictStr = Field(min_length=3, max_length=300)
    hotel_ids: list[UUID] | None = Field(None, max_length=5)

    _text = field_validator("text")(clean_text)

    @field_validator("text")
    @classmethod
    def long_enough(cls, v: str) -> str:
        v = " ".join(v.split())
        if len(v) < 3 or not MEANINGFUL.search(v):
            raise ValueError("слишком короткое описание")
        return v


class HotelierAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: StrictStr = Field(min_length=1, max_length=2000)

    _text = field_validator("text")(clean_text)

    @field_validator("text")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not MEANINGFUL.search(v):
            raise ValueError("ответ пустой")
        return v


class RoomsSide(BaseModel):
    model_config = ConfigDict(extra="forbid")
    facade_side: Literal["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    rooms: StrictStr = Field(default="", max_length=500)


class RoomsForm(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sides: list[RoomsSide] = Field(min_length=1, max_length=8)


class FactReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["confirm", "correct"]
    unit_id: UUID | None = None
    expected_version: StrictInt
    value: Any = None
    text: StrictStr | None = None

    _value = field_validator("value")(scalar)

    @field_validator("text")
    @classmethod
    def text_clean(cls, v: str | None) -> str | None:
        return clean_text(v) if v is not None else None


class AskTurn(BaseModel):
    """Один прошлый вопрос-ответ диалога с агентом (контекст для следующего ответа)."""

    model_config = ConfigDict(extra="forbid")
    question: StrictStr = Field(min_length=1, max_length=500)
    answer: StrictStr = Field(min_length=1, max_length=600)


class HotelAskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: StrictStr = Field(min_length=1, max_length=500)
    history: list[AskTurn] = Field(default_factory=list, max_length=6)

    _q = field_validator("question")(clean_text)

    @field_validator("question")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not MEANINGFUL.search(v):
            raise ValueError("вопрос пустой")
        return v
