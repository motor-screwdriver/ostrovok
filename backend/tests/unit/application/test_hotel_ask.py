"""«Агент по отелю»: LLM-ответ по фактам карточки, фильтр выдуманных кодов, фолбэк без LLM."""

import pytest
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

from odin_api.application.hotel_ask import HotelAskService

HID = "11111111-1111-1111-1111-111111111111"
DETAIL = {
    "hotel": {"name": "Test Hotel"},
    "features": [
        {"feature_code": "quiet_side", "title": "Тихая сторона", "value": True, "status": "known"},
        {
            "feature_code": "walk_to_beach",
            "title": "Пешком до пляжа",
            "value": 12,
            "value_unit": "min",
            "status": "known",
        },
        {"feature_code": "sea_view", "title": "Вид на море", "value": None, "status": "unknown"},  # не тащим в контекст
    ],
}


class FakeStore:
    def __init__(self, detail: dict = DETAIL):
        self.doc = detail

    async def detail(self, hotel_id: str):
        return self.doc if hotel_id == HID else None


ANSWER = {"answer": "Да, сторона тихая.", "cited_feature_codes": ["quiet_side", "invented_code"]}


async def test_llm_answer_filters_invented_codes_and_unknown_facts():
    svc = HotelAskService(FakeStore(), FakeLLM({"hotel_chat": ANSWER}))

    body = await svc.ask(HID, "тихо ли?", [])

    assert body["answer"] == "Да, сторона тихая." and body["generated_by"] == "llm"
    assert [f["feature_code"] for f in body["facts"]] == ["quiet_side"]


async def test_llm_unavailable_falls_back_to_facts():
    svc = HotelAskService(FakeStore(), FakeLLM({"hotel_chat": LLMUnavailable("нет ключа")}))

    body = await svc.ask(HID, "тихо ли?", [])

    assert body["generated_by"] == "fallback" and "Тихая сторона: да" in body["answer"]
    assert body["facts"][0]["feature_code"] == "quiet_side"


async def test_unknown_hotel_raises_not_found():
    svc = HotelAskService(FakeStore(), FakeLLM({"hotel_chat": ANSWER}))

    with pytest.raises(Exception) as exc:
        await svc.ask("22222222-2222-2222-2222-222222222222", "тихо?", [])
    assert exc.value.__class__.__name__ == "NotFound"


async def test_history_passed_to_llm():
    llm = FakeLLM({"hotel_chat": ANSWER})
    svc = HotelAskService(FakeStore(), llm)

    await svc.ask(HID, "а про пляж?", [{"question": "тихо?", "answer": "Да."}])

    import json

    payload = json.loads(llm.requests[0].user)
    assert payload["history"] == [{"question": "тихо?", "answer": "Да."}] and payload["question"] == "а про пляж?"


class FakeJournal:
    def __init__(self) -> None:
        self.logged: list[tuple[str, str]] = []

    async def log_chat_question(self, hotel_id: str, question: str) -> None:
        self.logged.append((hotel_id, question))


async def test_unanswered_question_is_journaled_answered_is_not():
    journal = FakeJournal()
    svc = HotelAskService(FakeStore(), FakeLLM({"hotel_chat": LLMUnavailable("нет ключа")}), journal)

    await svc.ask(HID, "про бар что-нибудь?", [])  # фолбэк: совпадений нет — пробел карточки
    await svc.ask(HID, "тихо ли?", [])  # фолбэк с фактом — в журнал не попадает

    assert journal.logged == [(HID, "про бар что-нибудь?")]


async def test_context_fits_byte_budget_and_keeps_matched_fact():
    # шлюз режет вызовы сверх байтового бюджета (LLM_TOKENS_PER_MINUTE): промпт обязан влезать
    import json

    from odin_api.application.hotel_ask import MAX_USER_BYTES

    big = dict(DETAIL)
    big["features"] = [
        {"feature_code": "quiet_side", "title": "Тихая сторона", "value": True, "status": "known"},
        *[
            {
                "feature_code": f"filler_{i}",
                "title": f"Длинное название признака номер {i} для переполнения бюджета",
                "value": i,
                "status": "known",
            }
            for i in range(200)
        ],
    ]
    llm = FakeLLM({"hotel_chat": ANSWER})
    svc = HotelAskService(FakeStore(big), llm)

    await svc.ask(HID, "тихая сторона есть?", [])

    user = llm.requests[0].user
    assert len(user.encode()) <= MAX_USER_BYTES
    codes = [f["feature_code"] for f in json.loads(user)["facts"]]
    assert codes[0] == "quiet_side" and len(codes) < 201  # совпавший факт не вытеснили, хвост отрезан
