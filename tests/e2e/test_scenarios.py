"""Ключевые сценарии ТЗ 10.2 (уровень 4). Порядок важен: 5 останавливает mcp-tools-e2e."""

import httpx

from conftest import compose, search, wait_for


def _observation_ids(api: httpx.Client, hotel_id: str) -> set[str]:
    resp = api.get(f"/api/v1/hotels/{hotel_id}/observations")
    assert resp.status_code == 200
    return {o["id"] for o in resp.json()}


def test_1_sunset_query_when_searched_then_top_hotels_explained_with_real_observations(api: httpx.Client) -> None:
    body = search(api, "тихий номер с видом на закат недалеко от моря")

    codes = {c["feature_code"] for c in body["parsed"]["must"] + body["parsed"]["nice"]}
    assert {"sunset_view", "walk_to_beach"} <= codes
    # с #7 «тихий номер» — quiet_room (знает отельер), «тихая сторона» — quiet_side (карта шума по фасадам)
    assert codes & {"quiet_room", "quiet_side"}, codes
    assert body["results"], "пустая выдача"
    top = body["results"][0]
    assert any(m["feature_code"] == "sunset_view" and m["status"] == "match" for m in top["matches"])
    for result in body["results"][:3]:
        known = _observation_ids(api, result["hotel"]["id"])
        for sentence in result["explanation"]["sentences"]:
            assert sentence["observation_ids"], sentence
            assert set(sentence["observation_ids"]) <= known, sentence


def test_2_unknown_feature_when_requested_then_created_computed_and_used(api: httpx.Client) -> None:
    body = search(api, "рядом зарядка для электромобиля")
    proposed = [p for p in body["pending_features"] if p["status"] == "proposed"]
    if proposed:  # поиск только предлагает; создаёт кнопка «Добавить признак» — POST /catalog/features
        resp = api.post("/api/v1/catalog/features", json={"text": proposed[0]["text"]})
        assert resp.status_code in (200, 202), resp.text
        request_id = resp.json()["request_id"]

        def ready() -> dict | None:  # type: ignore[type-arg]
            p = api.get(f"/api/v1/catalog/requests/{request_id}").json()
            assert p["status"] != "rejected", p
            return p if p["status"] == "ready" else None

        progress = wait_for(ready, timeout=300)
        assert progress["done"] > 0
    again = search(api, "рядом зарядка для электромобиля")
    codes = {c["feature_code"] for c in again["parsed"]["must"] + again["parsed"]["nice"]}
    assert "ev_charging_nearby" in codes
    assert any(m["feature_code"] == "ev_charging_nearby" for r in again["results"] for m in r["matches"])


def test_3_hotelier_answer_when_submitted_then_value_updated_and_search_uses_it(api: httpx.Client) -> None:
    hotels = [h for h in api.get("/api/v1/hotelier/hotels").json() if h["open_questions"] > 0]
    open_pets = (
        q
        for h in hotels
        for q in api.get(f"/api/v1/hotelier/{h['hotel']['id']}/questions", params={"status": "open"}).json()
        if q["feature_code"] == "pets_allowed"
    )
    question = next(open_pets, None)
    assert question, "нет открытых вопросов про животных"
    hotel_id = question["hotel_id"]

    resp = api.post(f"/api/v1/hotelier/questions/{question['id']}/answer", json={"text": "Да, принимаем собак до 45 кг, 15 € в сутки"})
    assert resp.status_code == 202, resp.text
    answered = wait_for(lambda: (q := api.get(f"/api/v1/hotelier/questions/{question['id']}").json())["status"] == "answered" and q, 120)
    assert answered["parsed"]["understood"] is True

    def fact() -> dict | None:  # type: ignore[type-arg]
        facts = api.get(f"/api/v1/hotelier/{hotel_id}/facts").json()
        f = next((f for f in facts if f["feature_code"] == question["feature_code"]), None)
        return f if f and any(o["method"] == "hotelier" for o in f["observations"]) and not f["has_conflict"] else None

    attested = wait_for(fact, 120)
    # с #7 ответ отельера — заявление, а не независимое подтверждение: значение берётся, статус остаётся unknown
    # с verification_status=hotelier_attested, и поиск засчитывает его с attestation_confidence
    assert attested["value"] is True, attested
    assert attested["status"] == "known" or attested["details"].get("verification_status") == "hotelier_attested"
    found = search(api, "с собакой до 45 кг", limit=15)  # максимум контракта; отель в выдаче благодаря ответу
    assert any(r["hotel"]["id"] == hotel_id for r in found["results"])


def test_4_refresh_when_clock_moved_past_ttl_then_stale_and_recheck_jobs(api: httpx.Client) -> None:
    out = compose("exec", "-T", "worker-e2e", "python", "-m", "odin_agents", "refresh", "--clock-offset-days", "800")
    assert "stale" in out.lower() or "refresh" in out.lower(), out
    features = api.get("/api/v1/catalog/features").json()
    assert sum(f["coverage"]["stale"] for f in features) > 0


def test_5_mcp_down_when_searching_then_works_on_stored_values_without_500(api: httpx.Client) -> None:
    compose("stop", "mcp-tools-e2e")
    try:
        status = wait_for(lambda: (s := api.get("/api/v1/status").json()) and any(
            c["kind"] == "mcp" and c["status"] != "ok" for c in s["components"]) and s, 60)
        assert status
        for query in ["тихий номер с видом на закат недалеко от моря", "с собакой до 10 кг, рядом парк", "чистый воздух"]:
            resp = api.post("/api/v1/search", json={"query": query})
            assert resp.status_code == 200, resp.text
        assert api.get("/api/v1/hotels").status_code == 200
    finally:
        compose("start", "mcp-tools-e2e")
