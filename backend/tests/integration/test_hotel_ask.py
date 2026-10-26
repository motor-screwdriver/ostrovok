"""«Агент по отелю» через API: LLM-ответ по фактам, фолбэк без LLM, ошибки."""

import uuid

import pytest
from helpers import H1
from odin_common.llm.fake import FakeLLM

pytestmark = pytest.mark.integration

ANSWER = {"answer": "Тихая сторона есть: западный фасад.", "cited_feature_codes": ["quiet_side"]}


async def test_ask_answers_with_facts_from_hotel_card(make_client):
    client = make_client(llm=FakeLLM({"hotel_chat": ANSWER}))

    r = await client.post(f"/api/v1/hotels/{H1}/ask", json={"question": "есть тихая сторона?"})

    body = r.json()
    assert r.status_code == 200 and body["generated_by"] == "llm"
    assert body["answer"] == "Тихая сторона есть: западный фасад."
    # признак фасадный: в facts обе стороны здания со своими значениями и подписью юнита
    codes = [f["feature_code"] for f in body["facts"]]
    assert codes == ["quiet_side", "quiet_side"]
    assert {f["value"] for f in body["facts"]} == {True, False}
    assert all(f["unit_label"] for f in body["facts"])


async def test_ask_without_llm_falls_back_to_stored_data(client):
    r = await client.post(f"/api/v1/hotels/{H1}/ask", json={"question": "тихая сторона есть?"})

    body = r.json()
    assert r.status_code == 200 and body["generated_by"] == "fallback"
    assert "Тихая сторона" in body["answer"] and body["facts"]


async def test_ask_unknown_question_gets_honest_fallback(client):
    r = await client.post(f"/api/v1/hotels/{H1}/ask", json={"question": "а спа есть?"})

    body = r.json()
    assert r.status_code == 200 and "данных по отелю нет" in body["answer"] and body["facts"] == []


async def test_ask_passes_history_and_answers_in_context(make_client):
    llm = FakeLLM({"hotel_chat": ANSWER})
    client = make_client(llm=llm)

    r = await client.post(
        f"/api/v1/hotels/{H1}/ask",
        json={"question": "а ещё?", "history": [{"question": "тихо?", "answer": "Да, тихо."}]},
    )

    assert r.status_code == 200
    import json

    payload = json.loads(llm.requests[0].user)
    assert payload["history"] == [{"question": "тихо?", "answer": "Да, тихо."}]


@pytest.mark.parametrize(
    ("hotel", "body", "status"),
    [
        (str(uuid.uuid4()), {"question": "тихо?"}, 404),
        (H1, {"question": "   "}, 422),
        (H1, {"question": "x" * 501}, 422),
        (H1, {}, 422),
        (H1, {"question": "тихо?", "history": [{"question": "", "answer": "да"}]}, 422),
        ("zzz", {"question": "тихо?"}, 422),
    ],
)
async def test_ask_errors(client, hotel, body, status):
    r = await client.post(f"/api/v1/hotels/{hotel}/ask", json=body)
    assert r.status_code == status


async def test_ask_llm_down_still_answers(client):
    # дефолтный клиент без ответа hotel_chat -> LLMUnavailable -> фолбэк, не 500
    r = await client.post(f"/api/v1/hotels/{H1}/ask", json={"question": "пляж далеко?"})

    assert r.status_code == 200 and r.json()["generated_by"] == "fallback"


async def test_unanswered_ask_lands_in_hotelier_passport(client):
    # вопрос без фактов попадает в «упущенные» паспорта; вопрос с фактом — нет
    await client.post(f"/api/v1/hotels/{H1}/ask", json={"question": "Есть ли бассейн?"})
    await client.post(f"/api/v1/hotels/{H1}/ask", json={"question": "есть ли бассейн"})
    await client.post(f"/api/v1/hotels/{H1}/ask", json={"question": "тихая сторона есть?"})

    body = (await client.get(f"/api/v1/hotelier/{H1}/passport")).json()

    assert len(body["chat_questions"]) == 1
    top = body["chat_questions"][0]
    assert top["times_asked"] == 2 and top["last_at"]
    assert top["question"] == "есть ли бассейн"  # последняя формулировка
