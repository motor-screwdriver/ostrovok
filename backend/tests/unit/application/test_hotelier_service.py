from datetime import UTC, datetime

import pytest
from fakes import FakeHotelierStore
from odin_common.clock import FixedClock

from odin_api.application.errors import InvalidInput, NotFound, VersionConflict
from odin_api.application.hotelier import HotelierService

HOTEL = "00000000-0000-0000-0000-000000000001"


def service():
    store = FakeHotelierStore()
    return HotelierService(store, None, FixedClock(datetime(2026, 1, 1, tzinfo=UTC))), store  # type: ignore[arg-type]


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
