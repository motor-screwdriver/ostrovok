import uuid

import pytest
from fixtures import uid
from helpers import H1, H2, H4
from odin_common.db.service_tables import jobs, search_log
from sqlalchemy import func, select, text

pytestmark = pytest.mark.integration
Q_CONFLICT, Q_CLOSED = str(uid("q/conflict")), str(uid("q/closed"))


async def test_hotelier_hotels_count_open_questions_and_conflicts(client):
    body = (await client.get("/api/v1/hotelier/hotels")).json()

    by_id = {x["hotel"]["id"]: x for x in body}
    assert (by_id[H4]["open_questions"], by_id[H4]["conflicts"]) == (1, 1)  # закрытый вопрос не считается
    assert (by_id[H1]["open_questions"], by_id[H1]["conflicts"]) == (0, 0)


async def test_questions_list_and_status_filter(client):
    allq = (await client.get(f"/api/v1/hotelier/{H4}/questions")).json()
    closed = (await client.get(f"/api/v1/hotelier/{H4}/questions?status=closed")).json()

    assert {q["id"] for q in allq} == {Q_CONFLICT, Q_CLOSED}
    assert [q["id"] for q in closed] == [Q_CLOSED]
    assert allq[0]["feature_title"] and allq[0]["reason"] in {"conflict", "manual"}


@pytest.mark.parametrize(("path", "status"), [(f"/api/v1/hotelier/{uuid.uuid4()}/questions", 404),
                                              (f"/api/v1/hotelier/{H4}/questions?status=weird", 422),
                                              ("/api/v1/hotelier/zzz/questions", 422),
                                              (f"/api/v1/hotelier/questions/{uuid.uuid4()}", 404),
                                              ("/api/v1/hotelier/questions/zzz", 422)])  # fmt: skip
async def test_question_read_errors(client, path, status):
    assert (await client.get(path)).status_code == status


async def test_get_question_returns_context(client):
    body = (await client.get(f"/api/v1/hotelier/questions/{Q_CONFLICT}")).json()

    assert body["status"] == "open" and body["context"] == {"values": [True, False]} and body["unit_id"]


async def test_answer_moves_question_to_parsing_and_enqueues_priority_job(client, seeded):
    r = await client.post(f"/api/v1/hotelier/questions/{Q_CONFLICT}/answer", json={"text": "Да, с собаками до 15 кг"})

    body = r.json()
    assert r.status_code == 202 and body["status"] == "parsing" and body["answer_text"] == "Да, с собаками до 15 кг"
    assert body["answered_at"] and body["answered_by"] == "hotelier"
    async with seeded.connect() as conn:
        job = (await conn.execute(select(jobs))).one()
    assert (job.kind, job.priority, job.payload) == ("hotelier_answer", 10, {"question_id": Q_CONFLICT})


@pytest.mark.parametrize("question", [Q_CLOSED, Q_CONFLICT])
async def test_answer_closed_or_already_answered_question_is_409(client, question):
    url = f"/api/v1/hotelier/questions/{question}/answer"
    if question == Q_CONFLICT:
        assert (await client.post(url, json={"text": "да"})).status_code == 202

    r = await client.post(url, json={"text": "ещё раз"})

    assert r.status_code == 409 and r.json()["error"]["code"] == "version_conflict"


async def test_answer_does_not_create_second_job_on_rejected_repeat(client, seeded):
    url = f"/api/v1/hotelier/questions/{Q_CONFLICT}/answer"
    await client.post(url, json={"text": "да"})
    await client.post(url, json={"text": "нет"})

    async with seeded.connect() as conn:
        assert len((await conn.execute(select(jobs))).all()) == 1


@pytest.mark.parametrize(("question", "body", "status"), [(str(uuid.uuid4()), {"text": "да"}, 404),
                                                          (Q_CONFLICT, {"text": ""}, 422),
                                                          (Q_CONFLICT, {"text": "   "}, 422),
                                                          (Q_CONFLICT, {"text": "x" * 2001}, 422),
                                                          (Q_CONFLICT, {}, 422),
                                                          ("zzz", {"text": "да"}, 422)])  # fmt: skip
async def test_answer_errors(client, question, body, status):
    assert (await client.post(f"/api/v1/hotelier/questions/{question}/answer", json=body)).status_code == status


async def test_facts_list_what_system_knows_about_hotel(client):
    body = (await client.get(f"/api/v1/hotelier/{H1}/facts")).json()

    assert {f["feature_code"] for f in body} == {
        "quiet_side",
        "sunset_view",
        "sea_view",
        "walk_to_beach",
        "pets_allowed",
        "kids_playground",
        "family_quiet",
        "tourist_crowd",  # attention-признак: спокойная «низкая» толпа тоже факт паспорта
    }
    assert all("hotel_id" not in f and f["observations"] for f in body)


async def test_facts_unknown_hotel_is_404(client):
    assert (await client.get(f"/api/v1/hotelier/{uuid.uuid4()}/facts")).status_code == 404


async def test_passport_counts_readiness_and_missed_queries(client, seeded):
    def _parsed(hotel_id: str, code: str) -> dict:
        return {"must": [{"feature_code": code}], "nice": [], "_context": {"hotel_ids": [hotel_id]}}

    searches = [
        (H1, "pediatric_hospital", "тихо и детская больница рядом"),
        (H1, "pediatric_hospital", "отель рядом с детской больницей"),
        (H1, "air_quality", "чистый воздух"),
        (H2, "pediatric_hospital", "поиск другого отеля"),  # чужая выдача не считается
    ]
    async with seeded.begin() as conn:
        for i, (hotel, code, query) in enumerate(searches):
            await conn.execute(
                search_log.insert().values(
                    query=query,
                    parsed=_parsed(hotel, code),
                    unmapped=[],
                    result_count=1,
                    created_at=func.now() - text(f"interval '{i + 1} minutes'"),
                )
            )

    body = (await client.get(f"/api/v1/hotelier/{H1}/passport")).json()

    # pediatric_hospital и air_quality без данных; в срезе каталога 11 признаков
    assert body["readiness"] == {"known": 8, "total": 11}
    assert [(m["feature_code"], m["times_asked"]) for m in body["missed_queries"]] == [
        ("pediatric_hospital", 2),
        ("air_quality", 1),
    ]
    top = body["missed_queries"][0]
    assert top["title"] == "Детская больница рядом"
    assert top["last_query"] == "тихо и детская больница рядом"  # строки по убыванию даты
    assert top["last_at"]


async def test_passport_unknown_hotel_is_404(client):
    assert (await client.get(f"/api/v1/hotelier/{uuid.uuid4()}/passport")).status_code == 404


async def test_review_confirm_with_current_version_is_accepted_and_enqueued(client, seeded):
    r = await client.post(
        f"/api/v1/hotelier/{H2}/facts/pets_allowed", json={"action": "confirm", "expected_version": 3}
    )

    assert r.status_code == 202 and r.json()["status"] == "accepted" and isinstance(r.json()["job_id"], int)
    async with seeded.connect() as conn:
        job = (await conn.execute(select(jobs))).one()
    assert job.kind == "fact_review" and job.priority == 10
    assert job.payload["unit_id"] == str(uid("h2.hotel")) and job.payload["action"] == "confirm"


async def test_review_same_request_twice_returns_same_job(client):
    body = {"action": "correct", "expected_version": 3, "value": False}
    path = f"/api/v1/hotelier/{H2}/facts/pets_allowed"

    first, second = await client.post(path, json=body), await client.post(path, json=body)

    assert first.json()["job_id"] == second.json()["job_id"]


async def test_review_with_stale_version_is_409_and_creates_no_job(client, seeded):
    r = await client.post(
        f"/api/v1/hotelier/{H2}/facts/pets_allowed", json={"action": "confirm", "expected_version": 2}
    )

    assert r.status_code == 409 and r.json()["error"]["details"]["current_version"] == 3
    async with seeded.connect() as conn:
        assert (await conn.execute(select(jobs))).all() == []


async def test_review_feature_on_several_units_needs_unit_id(client):
    path = f"/api/v1/hotelier/{H1}/facts/quiet_side"
    body = {"action": "confirm", "expected_version": 3}

    ambiguous = await client.post(path, json=body)
    chosen = await client.post(path, json={**body, "unit_id": str(uid("h1.W"))})

    assert ambiguous.status_code == 422 and chosen.status_code == 202


@pytest.mark.parametrize(
    ("hotel", "code", "body", "status"),
    [
        (H2, "pets_allowed", {"action": "correct", "expected_version": 3}, 422),  # исправление без значения
        (H2, "pets_allowed", {"action": "delete", "expected_version": 3}, 422),
        (H2, "pets_allowed", {"action": "confirm"}, 422),
        (H2, "pets_allowed", {"action": "confirm", "expected_version": 3, "unit_id": "zzz"}, 422),
        (H2, "sea_view_nope", {"action": "confirm", "expected_version": 3}, 404),  # такого факта нет
        (H2, "Bad Code", {"action": "confirm", "expected_version": 3}, 404),
        (str(uuid.uuid4()), "pets_allowed", {"action": "confirm", "expected_version": 3}, 404),
        (H2, "air_quality", {"action": "confirm", "expected_version": 1}, 404),  # признак есть, значения у отеля нет
    ],
)
async def test_review_errors(client, hotel, code, body, status):
    assert (await client.post(f"/api/v1/hotelier/{hotel}/facts/{code}", json=body)).status_code == status


async def test_repeated_identical_answer_after_reopen_creates_new_job(client, seeded):
    """Непонятый ответ агент возвращает в open; тот же текст повторно — новая задача, а не молчаливый дубль (M4)."""
    url = f"/api/v1/hotelier/questions/{Q_CONFLICT}/answer"
    assert (await client.post(url, json={"text": "ну как-то так"})).status_code == 202
    async with seeded.begin() as conn:
        await conn.execute(text("update hotelier_questions set status='open' where id=:i"), {"i": Q_CONFLICT})

    assert (await client.post(url, json={"text": "ну как-то так"})).status_code == 202

    async with seeded.connect() as conn:
        assert len((await conn.execute(select(jobs))).all()) == 2


async def test_review_confirm_then_correct_same_version_are_two_jobs(client):
    path = f"/api/v1/hotelier/{H2}/facts/pets_allowed"

    confirm = await client.post(path, json={"action": "confirm", "expected_version": 3})
    correct = await client.post(path, json={"action": "correct", "expected_version": 3, "value": False})
    other = await client.post(path, json={"action": "correct", "expected_version": 3, "value": True})
    again = await client.post(path, json={"action": "correct", "expected_version": 3, "value": True})

    ids = [r.json()["job_id"] for r in (confirm, correct, other)]
    assert len(set(ids)) == 3 and again.json()["job_id"] == other.json()["job_id"]
