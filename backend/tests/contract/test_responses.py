"""Каждый эндпоинт (счастливый путь и все описанные ошибки) отвечает ровно по contracts/openapi.yaml."""

import uuid

import pytest
from fixtures import uid
from helpers import H1, H2, H4
from openapi_check import validate

pytestmark = pytest.mark.contract
Q_CONFLICT, Q_CLOSED = str(uid("q/conflict")), str(uid("q/closed"))
GHOST = str(uuid.uuid4())
REVIEW = {"action": "confirm", "expected_version": 3}

CASES = [
    # (метод, шаблон пути из контракта, фактический путь, тело, ожидаемый статус)
    ("GET", "/health", "/health", None, 200),
    ("GET", "/api/v1/status", "/api/v1/status", None, 200),
    ("POST", "/api/v1/search", "/api/v1/search", {"query": "тихая сторона с видом на закат недалеко от моря"}, 200),
    ("POST", "/api/v1/search", "/api/v1/search", {"query": "тихо, ледяной каток", "limit": 2}, 200),
    ("POST", "/api/v1/search", "/api/v1/search", {"query": ""}, 422),
    ("POST", "/api/v1/search/reels", "/api/v1/search/reels", {"query": "тихая сторона"}, 200),
    ("POST", "/api/v1/search/reels", "/api/v1/search/reels", {"query": ""}, 422),
    ("GET", "/api/v1/locations", "/api/v1/locations", None, 200),
    ("GET", "/api/v1/hotels", "/api/v1/hotels?limit=3", None, 200),
    ("GET", "/api/v1/hotels", "/api/v1/hotels?limit=0", None, 422),
    ("GET", "/api/v1/hotels/{hotel_id}", f"/api/v1/hotels/{H1}", None, 200),
    ("GET", "/api/v1/hotels/{hotel_id}", f"/api/v1/hotels/{H4}", None, 200),
    ("GET", "/api/v1/hotels/{hotel_id}", f"/api/v1/hotels/{GHOST}", None, 404),
    ("GET", "/api/v1/hotels/{hotel_id}", "/api/v1/hotels/zzz", None, 422),
    ("GET", "/api/v1/hotels/{hotel_id}/observations", f"/api/v1/hotels/{H1}/observations", None, 200),
    ("GET", "/api/v1/hotels/{hotel_id}/observations", f"/api/v1/hotels/{GHOST}/observations", None, 404),
    ("GET", "/api/v1/hotels/{hotel_id}/observations", f"/api/v1/hotels/{H1}/observations?feature_code=!", None, 200),
    ("GET", "/api/v1/hotels/{hotel_id}/room-request", f"/api/v1/hotels/{H1}/room-request?codes=quiet_side", None, 200),
    ("GET", "/api/v1/hotels/{hotel_id}/room-request", f"/api/v1/hotels/{H4}/room-request", None, 200),
    ("GET", "/api/v1/hotels/{hotel_id}/room-request", f"/api/v1/hotels/{GHOST}/room-request", None, 404),
    ("GET", "/api/v1/hotels/{hotel_id}/room-request", f"/api/v1/hotels/{H1}/room-request?codes=DROP!", None, 422),
    ("GET", "/api/v1/compare", f"/api/v1/compare?ids={H1},{H2},{H4}", None, 200),
    ("GET", "/api/v1/compare", f"/api/v1/compare?ids={H1},{GHOST}", None, 404),
    ("GET", "/api/v1/compare", f"/api/v1/compare?ids={H1}", None, 422),
    ("GET", "/api/v1/catalog/features", "/api/v1/catalog/features", None, 200),
    ("POST", "/api/v1/catalog/features", "/api/v1/catalog/features", {"text": "хочу тишину"}, 202),
    ("POST", "/api/v1/catalog/features", "/api/v1/catalog/features", {"text": "рядом зарядка для электромобиля"}, 202),
    ("POST", "/api/v1/catalog/features", "/api/v1/catalog/features", {"text": "a"}, 422),
    ("GET", "/api/v1/catalog/features/{code}", "/api/v1/catalog/features/pets_allowed", None, 200),
    ("GET", "/api/v1/catalog/features/{code}", "/api/v1/catalog/features/nope_nope", None, 404),
    ("GET", "/api/v1/catalog/requests/{request_id}", "/api/v1/catalog/requests/existing-quiet_side", None, 200),
    ("GET", "/api/v1/catalog/requests/{request_id}", "/api/v1/catalog/requests/nf-0000", None, 404),
    ("GET", "/api/v1/hotelier/hotels", "/api/v1/hotelier/hotels", None, 200),
    ("GET", "/api/v1/hotelier/{hotel_id}/questions", f"/api/v1/hotelier/{H4}/questions", None, 200),
    ("GET", "/api/v1/hotelier/{hotel_id}/questions", f"/api/v1/hotelier/{GHOST}/questions", None, 404),
    ("GET", "/api/v1/hotelier/{hotel_id}/questions", f"/api/v1/hotelier/{H4}/questions?status=x", None, 422),
    ("GET", "/api/v1/hotelier/questions/{question_id}", f"/api/v1/hotelier/questions/{Q_CONFLICT}", None, 200),
    ("GET", "/api/v1/hotelier/questions/{question_id}", f"/api/v1/hotelier/questions/{GHOST}", None, 404),
    ("GET", "/api/v1/hotelier/questions/{question_id}", "/api/v1/hotelier/questions/zzz", None, 422),
    ("POST", "/api/v1/hotelier/questions/{question_id}/answer", f"/api/v1/hotelier/questions/{Q_CONFLICT}/answer", {"text": "да"}, 202),
    ("POST", "/api/v1/hotelier/questions/{question_id}/answer", f"/api/v1/hotelier/questions/{Q_CLOSED}/answer", {"text": "да"}, 409),
    ("POST", "/api/v1/hotelier/questions/{question_id}/answer", f"/api/v1/hotelier/questions/{GHOST}/answer", {"text": "да"}, 404),
    ("POST", "/api/v1/hotelier/questions/{question_id}/answer", f"/api/v1/hotelier/questions/{Q_CONFLICT}/answer", {"text": ""}, 422),
    ("GET", "/api/v1/hotelier/{hotel_id}/facts", f"/api/v1/hotelier/{H4}/facts", None, 200),
    ("GET", "/api/v1/hotelier/{hotel_id}/facts", f"/api/v1/hotelier/{GHOST}/facts", None, 404),
    ("POST", "/api/v1/hotelier/{hotel_id}/facts/{feature_code}", f"/api/v1/hotelier/{H2}/facts/pets_allowed", REVIEW, 202),
    ("POST", "/api/v1/hotelier/{hotel_id}/facts/{feature_code}", f"/api/v1/hotelier/{H2}/facts/pets_allowed", {**REVIEW, "expected_version": 1}, 409),
    ("POST", "/api/v1/hotelier/{hotel_id}/facts/{feature_code}", f"/api/v1/hotelier/{H2}/facts/air_quality", REVIEW, 404),
    ("POST", "/api/v1/hotelier/{hotel_id}/facts/{feature_code}", f"/api/v1/hotelier/{H2}/facts/pets_allowed", {"action": "x"}, 422),
]  # fmt: skip


@pytest.mark.parametrize("case", CASES, ids=[f"{c[0]} {c[2]} -> {c[4]}" for c in CASES])
async def test_response_matches_contract(client, case):
    method, template, path, body, status = case

    response = await client.request(method, path, json=body)

    assert response.status_code == status, response.text
    validate(response, method, template)


async def test_search_503_and_health_503_match_contract(make_client):
    client = make_client(database_url="postgresql+asyncpg://odin:odin@127.0.0.1:1/odin")

    search = await client.post("/api/v1/search", json={"query": "тихо"})
    health = await client.get("/health")

    assert (search.status_code, health.status_code) == (503, 503)
    validate(search, "POST", "/api/v1/search")
    validate(health, "GET", "/health")


async def test_search_with_llm_explanations_matches_contract(make_client):
    import json

    from odin_common.llm.fake import FakeLLM

    llm = FakeLLM(
        {
            "explanation": lambda r: {
                "sentences": [
                    {"text": "Тихо.", "observation_ids": [json.loads(r.user)["facts"][0]["observation_ids"][0]]}
                ]
            }
        }
    )

    response = await make_client(llm=llm, explanation_mode="llm").post(
        "/api/v1/search", json={"query": "тихая сторона"}
    )

    validate(response, "POST", "/api/v1/search")
    assert response.json()["results"][0]["explanation"]["generated_by"] == "llm"


def test_contract_validator_rejects_a_wrong_body():
    import httpx

    wrong = httpx.Response(200, json={"status": "fine", "deps": {}}, headers={"content-type": "application/json"})

    with pytest.raises(AssertionError, match="status"):
        validate(wrong, "GET", "/health")
