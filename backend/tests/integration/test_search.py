"""Поиск через настоящее приложение и БД: скоринг, фильтры, объяснения, деградации, ошибки."""

import pytest
from helpers import H1, H2, H3, H4, H5, ids
from odin_common.db.service_tables import jobs, search_log
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM
from sqlalchemy import func, select, text

pytestmark = pytest.mark.integration
QUIET_SUNSET_SEA = "тихая сторона с видом на закат недалеко от моря"


async def search(client, query, **kw):
    r = await client.post("/api/v1/search", json={"query": query, **kw})
    assert r.status_code == 200, r.text
    return r.json()


async def test_search_vertical_slice_ranks_sunset_hotel_first_and_names_the_unit(client):
    body = await search(client, QUIET_SUNSET_SEA)

    first = body["results"][0]
    assert first["hotel"]["id"] == H1
    sunset = next(m for m in first["matches"] if m["feature_code"] == "sunset_view")
    assert sunset["status"] == "match" and sunset["unit_label"] == "западный фасад, с 5-го этажа"
    assert "западный фасад, с 5-го этажа" in first["explanation"]["text"]
    assert body["parsed"]["parsed_by"] == "rules" and body["degraded"] == []


async def test_search_known_mismatch_excludes_and_unknown_is_separate(client):
    body = await search(client, "тихая сторона")
    assert H3 not in ids(body)  # шумный: значение известно и не подходит
    scores = {r["hotel"]["id"]: r["score"] for r in body["results"]}
    assert set(scores) == {H1, H2}
    assert {r["hotel"]["id"] for r in body["needs_verification"]} == {H4, H5}


async def test_search_unit_level_feature_matches_when_any_unit_matches(client):
    body = await search(client, "тихая сторона")
    h1 = next(r for r in body["results"] if r["hotel"]["id"] == H1)
    quiet = h1["matches"][0]
    assert quiet["status"] == "match" and quiet["unit_label"] == "западный фасад"  # восточный шумный, западный — нет


async def test_search_detail_condition_filters_by_pet_weight(client):
    body = await search(client, "с собакой до 10 кг")

    assert H2 not in ids(body)  # собак нельзя
    by_id = {r["hotel"]["id"]: r for r in body["results"]}
    assert set(by_id) == {H1}
    pending = {r["hotel"]["id"]: r for r in body["needs_verification"]}
    h4_statuses = {m["status"] for m in pending[H4]["matches"]}
    assert h4_statuses == {"conflict"}


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("тихо в Грасии", {H2}),  # по district_code
        ("тихо в Ciutat Vella", {H1}),  # H3 внутри геометрии, но он шумный и отброшен
        ("номер у моря в Ciutat Vella", {H1, H3}),  # H3 без district_code найден через ST_Within
    ],
)
async def test_search_location_filters_hotels(client, query, expected):
    body = await search(client, query)
    assert set(ids(body)) == expected


async def test_search_district_only_query_explains_by_district(client):
    """«отель в Грасии» без условий: объяснение называет район, а не «не нашлось условий»."""
    body = await search(client, "отель в Грасии")
    assert body["parsed"]["location"] == "d:06" and set(ids(body)) == {H2, H4, H5}
    assert "Грасия" in body["results"][0]["explanation"]["text"]


async def test_search_by_hotel_name_finds_the_hotel(client):
    """«Casa Conflicts» — запрос по названию: отель найден, заявки на новый признак нет."""
    body = await search(client, "Casa Conflicts")
    assert ids(body) == [H4] and not body["needs_verification"]
    assert body["parsed"]["must"] == [] and body["parsed"]["unmapped"] == []
    assert body["results"][0]["explanation"]["text"] == "Отель найден по названию."
    assert body["pending_features"] == []


async def test_search_limit_cuts_results_after_ranking(client):
    body = await search(client, "тихая сторона с видом на закат", limit=1)
    assert ids(body) == [H1]


async def test_search_unmapped_part_creates_one_idempotent_new_feature_job(client, seeded):
    first = await search(client, "тихая сторона, рядом зарядка для электромобиля", create_missing_features=True)
    second = await search(client, "Тихая сторона,  рядом ЗАРЯДКА для электромобиля", create_missing_features=True)

    pending = first["pending_features"][0]
    assert pending["text"] == "рядом зарядка для электромобиля" and pending["status"] == "creating"
    assert pending["request_id"] == second["pending_features"][0]["request_id"]
    async with seeded.connect() as conn:
        rows = (await conn.execute(select(jobs.c.kind, jobs.c.priority, jobs.c.payload))).all()
    assert [(r.kind, r.priority) for r in rows if r.kind == "new_feature"] == [("new_feature", 10)]
    assert len([r for r in rows if r.kind == "collect"]) <= 20
    assert next(r for r in rows if r.kind == "new_feature").payload["text"] == "рядом зарядка для электромобиля"


async def test_search_by_default_only_proposes_unmapped_and_enqueues_nothing(client, seeded):
    body = await search(client, "тихая сторона, рядом зарядка для электромобиля")  # флаг не передан

    assert [p["status"] for p in body["pending_features"]] == ["proposed"]
    assert body["pending_features"][0]["request_id"] is None
    async with seeded.connect() as conn:
        assert (await conn.execute(select(func.count()).select_from(jobs))).scalar_one() == 0


async def test_search_create_missing_features_false_only_proposes(client, seeded):
    body = await search(client, "рядом парк", create_missing_features=False)
    assert body["pending_features"][0]["status"] == "proposed" and body["needs_verification"]
    async with seeded.connect() as conn:
        assert (await conn.execute(select(func.count()).select_from(jobs))).scalar_one() == 0


async def test_search_whole_query_unmapped_lists_all_hotels_alphabetically(client):
    body = await search(client, "ледяной каток на крыше", create_missing_features=False)
    assert not body["results"]
    names = [r["hotel"]["name"] for r in body["needs_verification"]]
    assert names == sorted(names, key=str.casefold) and len(names) == 5
    assert body["parsed"]["must"] == [] and "не нашлось условий" in body["needs_verification"][0]["explanation"]["text"]


async def test_search_writes_search_log_with_query_id(client, seeded):
    body = await search(client, "тихая сторона, ледяной каток", create_missing_features=False)

    async with seeded.connect() as conn:
        row = (await conn.execute(select(search_log).where(search_log.c.id == body["query_id"]))).one()
    assert row.query == "тихая сторона, ледяной каток" and row.unmapped == ["ледяной каток"]
    assert row.result_count == len(body["results"]) and row.parsed["must"][0]["feature_code"] == "quiet_side"


async def test_search_empty_hotel_table_returns_empty_results(client, seeded):
    async with seeded.begin() as conn:
        await conn.execute(text("DELETE FROM hotels"))
    assert (await search(client, "тихая сторона"))["results"] == []


QU_ANSWER = {
    "must": [{"feature_code": "quiet_side", "op": "eq", "value": True, "detail": None, "source_text": "тихий"}],
    "nice": [{"feature_code": "sea_view", "op": "eq", "value": True, "detail": None, "source_text": "море"}],
    "location": "d:06",
    "unmapped": ["пляжный волейбол"],
}


async def test_search_uses_llm_understanding_when_available(make_client):
    llm = FakeLLM({"query_understanding": QU_ANSWER})
    client = make_client(llm=llm, search_mode="llm")
    body = await search(client, "тихо, желательно море, в Грасии, пляжный волейбол", create_missing_features=False)

    assert body["parsed"]["parsed_by"] == "llm" and body["parsed"]["location"] == "d:06"
    assert set(ids(body)) == {H2} and body["parsed"]["unmapped"] == ["пляжный волейбол"]
    assert {r["hotel"]["id"] for r in body["needs_verification"]} == {H4, H5}


async def test_search_second_identical_query_is_served_from_redis(make_client):
    llm = FakeLLM({"query_understanding": QU_ANSWER})
    client = make_client(llm=llm, search_mode="llm")
    await search(client, "Тихо в Грасии", create_missing_features=False)
    await search(client, "тихо  в грасии", create_missing_features=False)
    assert [r.purpose for r in llm.requests].count("query_understanding") == 1


async def test_search_accepts_valid_llm_explanation_and_rejects_invented_reference(make_client):
    ok = FakeLLM({"explanation": lambda req: {"sentences": [{"text": "Тихо.", "observation_ids": [_first_id(req)]}]}})
    bad = FakeLLM(
        {
            "explanation": {
                "sentences": [{"text": "Выдумка.", "observation_ids": ["9" * 8 + "-0000-0000-0000-" + "0" * 12]}]
            }
        }
    )

    good_body = await search(make_client(llm=ok, explanation_mode="llm"), "тихая сторона", limit=1)
    bad_body = await search(make_client(llm=bad, explanation_mode="llm"), "тихая сторона", limit=1)

    assert good_body["results"][0]["explanation"]["generated_by"] == "llm"
    assert bad_body["results"][0]["explanation"]["generated_by"] == "template"
    for sentence in good_body["results"][0]["explanation"]["sentences"]:
        assert sentence["observation_ids"]


def _first_id(req):
    import json

    return json.loads(req.user)["facts"][0]["observation_ids"][0]


async def test_search_redis_down_still_answers_and_reports_degradation(make_client):
    client = make_client(
        redis_url="redis://127.0.0.1:1/0", llm=FakeLLM({"query_understanding": QU_ANSWER}), search_mode="llm"
    )

    body = await search(client, "тихо в Грасии", create_missing_features=False)

    assert body["degraded"] == ["redis"] and body["needs_verification"]


async def test_search_llm_down_in_live_mode_falls_back_to_rules_and_reports_it(make_client):
    client = make_client(llm=FakeLLM({"query_understanding": LLMUnavailable("лимит"), "explanation": LLMUnavailable("x")}),
                         llm_mode="live", search_mode="llm")  # fmt: skip

    body = await search(client, "тихая сторона")

    assert body["degraded"] == ["llm"] and body["parsed"]["parsed_by"] == "rules"
    assert {r["explanation"]["generated_by"] for r in body["results"]} == {"template"}


async def test_search_tz_example_floor_and_side_applied_to_facade_units(client):
    body = await search(client, "с 5 этажа западная сторона закат")

    assert body["parsed"]["unit_filter"]["sides"] == ["W"] and body["parsed"]["unit_filter"]["floor_from"] == 5
    assert body["parsed"]["unmapped"] == [] and body["pending_features"] == []
    first = body["results"][0]
    assert first["hotel"]["id"] == H1
    sunset = next(m for m in first["matches"] if m["feature_code"] == "sunset_view")
    assert sunset["status"] == "match" and sunset["unit_label"] == "западный фасад, с 5-го этажа"
    assert "западный фасад, с 5-го этажа" in first["explanation"]["text"]


async def test_search_east_side_sunset_excludes_hotels_without_matching_facade(client):
    body = await search(client, "закат, восточная сторона")

    assert H1 not in [r["hotel"]["id"] for r in body["results"]]  # у H1 восточный фасад без заката


async def test_search_dates_do_not_change_results_without_date_dependent_features(client):
    plain = await search(client, "тихая сторона")
    dated = await search(client, "тихая сторона", date_from="2026-07-01", date_to="2026-07-05")

    assert ids(dated) == ids(plain) and dated["degraded"] == []  # MCP не нужен — не трогаем


async def test_search_or_group_through_api_returns_group_and_both_alternatives(client):
    body = await search(client, "вид на море или вид на закат")

    groups = {c["feature_code"]: c.get("group") for c in body["parsed"]["must"]}
    assert groups == {"sea_view": "or1", "sunset_view": "or1"}
    h2 = next(r for r in body["needs_verification"] if r["hotel"]["id"] == H2)
    assert {m["feature_code"] for m in h2["matches"]} == {"sea_view", "sunset_view"}
