"""Маршруты REST. Форма ответов — по contracts/openapi.yaml; логика — в application."""

from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from odin_api.application.errors import NotFound
from odin_api.interface.container import Container
from odin_api.interface.schemas import (
    FactReview,
    HotelAskRequest,
    HotelierAnswer,
    NewFeatureRequest,
    RoomsForm,
    SearchRequest,
)


def container(request: Request) -> Container:
    c: Container = request.app.state.container
    return c


C = Annotated[Container, Depends(container)]
Token = Annotated[str | None, Header(alias="X-Hotelier-Token")]
Hotel = Annotated[UUID, ...]
router = APIRouter()


# ---------- system ----------
@router.get("/health", tags=["system"], operation_id="getHealth")
async def health(c: C) -> JSONResponse:
    body, db_ok = await c.status.health_report()
    return JSONResponse(body, status_code=200 if db_ok else 503)


@router.get("/api/v1/status", tags=["system"], operation_id="getStatus")
async def system_status(c: C) -> dict[str, Any]:
    return await c.status.system_status()


@router.get("/metrics", include_in_schema=False)
async def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ---------- search ----------
@router.post("/api/v1/search", tags=["search"], operation_id="search")
async def search(body: SearchRequest, c: C) -> dict[str, Any]:
    return await c.search.search(body.query, body.limit, body.create_missing_features, body.date_from, body.date_to)


@router.get("/api/v1/search/{query_id:uuid}", tags=["search"], operation_id="refreshSearch")
async def refresh_search(query_id: UUID, c: C) -> dict[str, Any]:
    return await c.search.refresh(str(query_id))


@router.post("/api/v1/search/reels", tags=["search"], operation_id="searchReels")
async def search_reels(body: SearchRequest, c: C) -> dict[str, Any]:
    return await c.search.reels(body.query, body.limit, body.create_missing_features, body.date_from, body.date_to)


@router.get("/media/site", include_in_schema=False)
async def site_photo(c: C, u: Annotated[str, Query(min_length=8, max_length=2048)]) -> Response:
    """Фото с сайта отеля (без CORS у источника) — только адреса из hotel_media; nginx кэширует ответ."""
    if c.media is None:
        raise NotFound("Фото не найдено", {})
    content, kind = await c.media.site_photo(u)
    return Response(content, media_type=kind, headers={"Cache-Control": "public, max-age=604800"})


@router.get("/api/v1/locations", tags=["search"], operation_id="listLocations")
async def locations(c: C) -> list[dict[str, Any]]:
    return await c.hotels.locations()


# ---------- hotels ----------
@router.get("/api/v1/hotels", tags=["hotels"], operation_id="listHotels")
async def list_hotels(
    c: C, limit: Annotated[int, Query(ge=1, le=500)] = 100, offset: Annotated[int, Query(ge=0)] = 0
) -> list[dict[str, Any]]:
    return await c.hotels.list_hotels(limit, offset)


@router.get("/api/v1/hotels/{hotel_id}", tags=["hotels"], operation_id="getHotel")
async def get_hotel(hotel_id: UUID, c: C) -> dict[str, Any]:
    return await c.hotels.detail(str(hotel_id))


@router.post("/api/v1/hotels/{hotel_id}/ask", tags=["hotels"], operation_id="askHotel")
async def ask_hotel(hotel_id: UUID, body: HotelAskRequest, c: C) -> dict[str, Any]:
    """«Агент по отелю»: ответ на вопрос гостя по фактам карточки (LLM с фолбэком на данные)."""
    return await c.ask.ask(
        str(hotel_id),
        body.question,
        [{"question": t.question, "answer": t.answer} for t in body.history],
    )


@router.get("/api/v1/hotels/{hotel_id}/observations", tags=["hotels"], operation_id="listObservations")
async def observations(
    hotel_id: UUID,
    c: C,
    feature_code: str | None = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await c.hotels.observations(str(hotel_id), feature_code, limit, offset)


@router.get("/api/v1/hotels/{hotel_id}/room-request", tags=["hotels"], operation_id="getRoomRequest")
async def room_request(hotel_id: UUID, c: C, codes: str | None = None) -> dict[str, Any]:
    return await c.hotels.room_request(str(hotel_id), codes)


@router.get("/api/v1/compare", tags=["hotels"], operation_id="compareHotels")
async def compare(ids: str, c: C) -> dict[str, Any]:
    return await c.hotels.compare(ids)


# ---------- catalog ----------
@router.get("/api/v1/catalog/features", tags=["catalog"], operation_id="listFeatures")
async def list_features(c: C) -> list[dict[str, Any]]:
    return await c.catalog.features()


@router.post("/api/v1/catalog/features", tags=["catalog"], operation_id="createFeature", status_code=202)
async def create_feature(body: NewFeatureRequest, c: C) -> dict[str, Any]:
    return await c.catalog.request_feature(
        body.text, [str(i) for i in body.hotel_ids] if body.hotel_ids is not None else None
    )


@router.get("/api/v1/catalog/features/{code}", tags=["catalog"], operation_id="getFeature")
async def get_feature(code: str, c: C) -> dict[str, Any]:
    return await c.catalog.feature(code)


@router.get("/api/v1/catalog/requests/{request_id}", tags=["catalog"], operation_id="getFeatureRequest")
async def feature_request(request_id: str, c: C) -> dict[str, Any]:
    return await c.catalog.progress(request_id)


# ---------- hotelier ----------
@router.get("/api/v1/hotelier/hotels", tags=["hotelier"], operation_id="listHotelierHotels")
async def hotelier_hotels(c: C) -> list[dict[str, Any]]:
    return await c.hotelier.hotel_list()


@router.get("/api/v1/hotelier/{hotel_id}/questions", tags=["hotelier"], operation_id="listQuestions")
async def questions(
    hotel_id: UUID, c: C, token: Token = None, status: Literal["open", "parsing", "answered", "closed"] | None = None
) -> list[dict[str, Any]]:
    return await c.hotelier.questions(str(hotel_id), status, token)


@router.get("/api/v1/hotelier/questions/{question_id}", tags=["hotelier"], operation_id="getQuestion")
async def get_question(question_id: UUID, c: C, token: Token = None) -> dict[str, Any]:
    return await c.hotelier.question(str(question_id), token)


@router.post(
    "/api/v1/hotelier/questions/{question_id}/answer", tags=["hotelier"], operation_id="answerQuestion",
    status_code=202,
)  # fmt: skip
async def answer(question_id: UUID, body: HotelierAnswer, c: C, token: Token = None) -> dict[str, Any]:
    return await c.hotelier.answer(str(question_id), body.text, token)


@router.get("/api/v1/hotelier/{hotel_id}/facts", tags=["hotelier"], operation_id="listFacts")
async def facts(hotel_id: UUID, c: C, token: Token = None) -> list[dict[str, Any]]:
    return await c.hotelier.facts(str(hotel_id), token)


@router.get("/api/v1/hotelier/{hotel_id}/passport", tags=["hotelier"], operation_id="getPassport")
async def passport(hotel_id: UUID, c: C, token: Token = None) -> dict[str, Any]:
    return await c.hotelier.passport(str(hotel_id), token)


@router.get("/api/v1/hotelier/{hotel_id}/rooms", tags=["hotelier"], operation_id="getRooms")
async def rooms(hotel_id: UUID, c: C, token: Token = None) -> dict[str, Any]:
    if c.rooms is None:
        raise NotFound("Форма номеров недоступна")
    return await c.rooms.get(str(hotel_id), token)


@router.post("/api/v1/hotelier/{hotel_id}/rooms", tags=["hotelier"], operation_id="submitRooms", status_code=202)
async def submit_rooms(hotel_id: UUID, body: RoomsForm, c: C, token: Token = None) -> dict[str, Any]:
    if c.rooms is None:
        raise NotFound("Форма номеров недоступна")
    return await c.rooms.submit(str(hotel_id), [s.model_dump() for s in body.sides], token)


@router.post(
    "/api/v1/hotelier/{hotel_id}/facts/{feature_code}", tags=["hotelier"], operation_id="reviewFact", status_code=202
)
async def review(hotel_id: UUID, feature_code: str, body: FactReview, c: C, token: Token = None) -> dict[str, Any]:
    payload = body.model_dump(mode="json")
    return await c.hotelier.review(str(hotel_id), feature_code, payload, token)
