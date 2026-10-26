from datetime import UTC, datetime
from typing import Any

import pytest
from fakes import FakeCatalogStore, FakeHotelierStore
from odin_common.clock import FixedClock

from odin_api.application.errors import InvalidInput, NotFound, VersionConflict
from odin_api.application.hotelier import HotelierService

HOTEL = "00000000-0000-0000-0000-000000000001"


class _FakeHotels:
    def __init__(self, views: list[dict[str, Any]]) -> None:
        self._views = views

    async def feature_views(self, hotel_ids: list[str], codes: list[str] | None = None) -> list[dict[str, Any]]:
        return self._views


def service(
    views: list[dict[str, Any]] | None = None, specs: dict[str, dict[str, Any]] | None = None
) -> tuple[HotelierService, FakeHotelierStore]:
    store = FakeHotelierStore()
    svc = HotelierService(
        store,
        _FakeHotels(views or []),
        FakeCatalogStore(specs or {}),
        FixedClock(datetime(2026, 1, 1, tzinfo=UTC)),
    )
    return svc, store


def body(**kw):
    return {"action": "confirm", "expected_version": 3, "unit_id": None, "value": None, "text": None, **kw}


async def test_review_current_version_enqueues_job():
    svc, store = service()

    out = await svc.review(HOTEL, "pets_allowed", body())

    assert out == {"status": "accepted", "job_id": 42}
    assert store.reviews[0]["expected_version"] == 3 and store.reviews[0]["unit_id"] == "u1"


async def test_review_stale_version_is_conflict_with_current_version():
    svc, store = service()

    with pytest.raises(VersionConflict) as err:
        await svc.review(HOTEL, "pets_allowed", body(expected_version=2))

    assert err.value.details["current_version"] == 3 and store.reviews == []


@pytest.mark.parametrize("kw", [{"action": "correct"}, {"action": "correct", "text": "   "}])
async def test_review_correct_without_value_or_text_is_invalid(kw):
    svc, _ = service()

    with pytest.raises(InvalidInput):
        await svc.review(HOTEL, "pets_allowed", body(**kw))


@pytest.mark.parametrize("kw", [{"value": False}, {"value": 0}, {"text": "только с маленькими"}])
async def test_review_correct_with_falsy_value_or_text_is_accepted(kw):
    svc, _ = service()

    assert (await svc.review(HOTEL, "pets_allowed", body(action="correct", **kw)))["status"] == "accepted"


@pytest.mark.parametrize(("row", "error"), [(None, NotFound), ("ambiguous", InvalidInput)])
async def test_review_missing_or_ambiguous_fact(row, error):
    svc, store = service()
    store.row = row

    with pytest.raises(error):
        await svc.review(HOTEL, "pets_allowed", body())


async def test_review_unknown_hotel_or_bad_code_is_not_found():
    svc, store = service()
    with pytest.raises(NotFound):
        await svc.review(HOTEL, "Bad Code", body())
    store.exists = False
    with pytest.raises(NotFound):
        await svc.review(HOTEL, "pets_allowed", body())


@pytest.mark.parametrize(("result", "error"), [("missing", NotFound), ("answered", VersionConflict),
                                                ("closed", VersionConflict), ("parsing", VersionConflict)])  # fmt: skip
async def test_answer_not_open_question_maps_to_error(result, error):
    svc, store = service()
    store.answer_result = result

    with pytest.raises(error):
        await svc.answer("q", "да")


async def test_answer_open_question_returns_updated_question():
    svc, _ = service()

    assert (await svc.answer("q", " да "))["status"] == "parsing"


SPECS = {
    "pets_allowed": {"title_ru": "Можно с животными"},
    "sunset_view": {"title_ru": "Закат из окна"},
    "air_quality": {"title_ru": "Чистый воздух"},
}


def _views(*codes: str) -> list[dict[str, Any]]:
    return [{"feature_code": c, "status": "known"} for c in codes]


async def test_passport_readiness_counts_known_features_of_catalog():
    svc, _ = service(views=_views("pets_allowed", "sunset_view", "не_в_каталоге"), specs=SPECS)

    body = await svc.passport(HOTEL)

    assert body["readiness"] == {"known": 2, "total": 3} and body["missed_queries"] == []


async def test_passport_collects_missed_queries_with_last_phrase():
    svc, store = service(views=_views("pets_allowed"), specs=SPECS)
    store.searched = [
        {  # строки приходят по убыванию даты: эта — самая свежая
            "query": "отель с чистым воздухом",
            "created_at": "2026-01-01T10:00:00+00:00",
            "parsed": {"must": [{"feature_code": "air_quality"}], "nice": []},
        },
        {
            "query": "тихо и чистый воздух",
            "created_at": "2025-12-31T10:00:00+00:00",
            "parsed": {
                "must": [{"feature_code": "air_quality"}, {"feature_code": "sunset_view"}],
                "nice": [{"feature_code": "pets_allowed"}],  # известный признак не считается упущенным
            },
        },
    ]

    body = await svc.passport(HOTEL)

    assert body["readiness"] == {"known": 1, "total": 3}
    assert body["missed_queries"] == [
        {
            "feature_code": "air_quality",
            "title": "Чистый воздух",
            "times_asked": 2,
            "last_query": "отель с чистым воздухом",
            "last_at": "2026-01-01T10:00:00+00:00",
        },
        {
            "feature_code": "sunset_view",
            "title": "Закат из окна",
            "times_asked": 1,
            "last_query": "тихо и чистый воздух",
            "last_at": "2025-12-31T10:00:00+00:00",
        },
    ]


async def test_passport_groups_unanswered_chat_questions():
    svc, store = service(views=_views("pets_allowed"), specs=SPECS)
    store.chats = [
        # строки приходят по убыванию даты: setdefault держит последнюю формулировку
        {"question": "Где ближайший бар?", "created_at": "2026-01-01T10:00:00+00:00"},
        {"question": "где  ближайший бар", "created_at": "2025-12-31T09:00:00+00:00"},
        {"question": "есть бассейн?", "created_at": "2025-12-30T09:00:00+00:00"},
    ]

    body = await svc.passport(HOTEL)

    # регистр/пробелы/знаки в конце не разносят один вопрос на два
    assert body["chat_questions"] == [
        {"question": "Где ближайший бар?", "times_asked": 2, "last_at": "2026-01-01T10:00:00+00:00"},
        {"question": "есть бассейн?", "times_asked": 1, "last_at": "2025-12-30T09:00:00+00:00"},
    ]


async def test_passport_unknown_hotel_is_not_found():
    svc, store = service(specs=SPECS)
    store.exists = False

    with pytest.raises(NotFound):
        await svc.passport(HOTEL)
