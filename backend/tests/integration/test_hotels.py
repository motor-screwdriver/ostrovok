import uuid

import pytest
from fixtures import VALUES, uid
from helpers import H1, H2, H3, H4, H5

pytestmark = pytest.mark.integration


async def test_list_hotels_sorted_by_name_with_summary_fields(client):
    body = (await client.get("/api/v1/hotels")).json()

    assert [h["name"] for h in body] == sorted((h["name"] for h in body), key=str)
    h1 = next(h for h in body if h["id"] == H1)
    assert h1["district"] == "Ciutat Vella" and h1["photo_url"] == "https://img/h1_t.jpg" and h1["stars"] is None


@pytest.mark.parametrize(
    ("query", "count"), [("limit=2", 2), ("limit=2&offset=4", 1), ("offset=99", 0), ("offset=99999999999999", 0)]
)
async def test_list_hotels_pagination(client, query, count):
    r = await client.get(f"/api/v1/hotels?{query}")

    assert r.status_code == 200 and len(r.json()) == count


@pytest.mark.parametrize("query", ["limit=0", "limit=501", "offset=-1", "limit=x"])
async def test_list_hotels_invalid_paging_is_422(client, query):
    r = await client.get(f"/api/v1/hotels?{query}")

    assert r.status_code == 422 and r.json()["error"]["code"] == "invalid_input"


async def test_hotel_detail_has_units_features_evidence_media_sources(client):
    body = (await client.get(f"/api/v1/hotels/{H1}")).json()

    assert body["hotel"]["name"] == "Hotel Marina Sunset" and body["website"] == "https://h1.example"
    assert [u["level"] for u in body["units"]] == ["hotel", "facade", "facade"]
    sunset = next(f for f in body["features"] if f["feature_code"] == "sunset_view" and f["value"] is True)
    assert sunset["unit_label"] == "западный фасад, с 5-го этажа" and sunset["title"]
    assert (
        sunset["observations"][0]["evidence"]["quote"] == "тест" and sunset["observations"][0]["source"] == "dsm_view"
    )
    assert sunset["observation_ids"] == [sunset["observations"][0]["id"]] and sunset["version"] == 3
    assert body["media"][0]["url"] == "https://img/h1.jpg" and body["sources"][0]["source"] == "osm"


async def test_hotel_detail_conflict_lists_both_values_and_open_question(client):
    body = (await client.get(f"/api/v1/hotels/{H4}")).json()

    pets = next(f for f in body["features"] if f["feature_code"] == "pets_allowed")
    assert pets["status"] == "conflict" and pets["has_conflict"] is True
    assert sorted(v["source"] for v in pets["conflict"]["values"]) == ["hotelier", "osm"]
    assert pets["conflict"]["question_id"] == str(uid("q/conflict")) and len(pets["observations"]) == 2


async def test_hotel_detail_without_values_is_still_a_card(client):
    body = (await client.get(f"/api/v1/hotels/{H5}")).json()

    assert body["features"] == [] and body["media"] == [] and len(body["units"]) == 1


async def test_hotel_detail_unknown_is_404_and_bad_uuid_is_422(client):
    missing = await client.get(f"/api/v1/hotels/{uuid.uuid4()}")
    invalid = await client.get("/api/v1/hotels/not-a-uuid")

    assert (missing.status_code, missing.json()["error"]["code"]) == (404, "not_found")
    assert (invalid.status_code, invalid.json()["error"]["code"]) == (422, "invalid_input")


async def test_observations_filter_by_feature_and_cover_all_units(client):
    allobs = (await client.get(f"/api/v1/hotels/{H1}/observations")).json()
    quiet = (await client.get(f"/api/v1/hotels/{H1}/observations?feature_code=quiet_side")).json()

    assert len(allobs) == len([v for v in VALUES if v[0].split(".")[0] == "h1"])  # счётчик живёт в сиде, не в тесте
    assert quiet[0]["method"] == "official_dataset" and quiet[0]["observed_at"].startswith("2026-10-24T12:00")


async def test_observations_hotel_without_observations_is_empty_list(client):
    assert (await client.get(f"/api/v1/hotels/{H5}/observations")).json() == []


@pytest.mark.parametrize(("path", "status"), [(f"/api/v1/hotels/{uuid.uuid4()}/observations", 404),
                                              ("/api/v1/hotels/zzz/observations", 422)])  # fmt: skip
async def test_observations_errors(client, path, status):
    assert (await client.get(path)).status_code == status


async def test_compare_highlights_differences_between_hotels(client):
    body = (await client.get(f"/api/v1/compare?ids={H1},{H2},{H5}")).json()

    assert [h["id"] for h in body["hotels"]] == [H1, H2, H5]
    rows = {r["feature_code"]: r for r in body["rows"]}
    pets = rows["pets_allowed"]
    assert pets["differs"] is True
    assert [(c["hotel_id"], c["value"], c["status"]) for c in pets["cells"]] == [
        (H1, True, "known"), (H2, False, "known"), (H5, None, "unknown")]  # fmt: skip
    assert body["rows"][0]["differs"] is True
    quiet_cells = rows["quiet_side"]["cells"]
    assert quiet_cells[0]["unit_label"] == "западный фасад" and quiet_cells[0]["details"] == {
        "db": 47,
        "verification_status": "independently_verified",
    }


async def test_compare_identical_values_do_not_differ(client):
    body = (await client.get(f"/api/v1/compare?ids={H1},{H2}")).json()

    quiet = next(r for r in body["rows"] if r["feature_code"] == "quiet_side")
    assert quiet["differs"] is False and quiet["cells"][1]["value"] is True


@pytest.mark.parametrize(
    ("ids", "status"),
    [
        (H1, 422),  # один отель
        (f"{H1},{H1}", 422),  # дубль = один отель
        (f"{H1},{H2},{H3},{H4}", 422),  # четыре
        (f"{H1},nope", 422),
        ("", 422),
        (f"{H1},{uuid.uuid4()}", 404),
    ],
)
async def test_compare_invalid_ids(client, ids, status):
    r = await client.get("/api/v1/compare", params={"ids": ids})

    assert r.status_code == status and "error" in r.json()


async def test_compare_without_ids_param_is_422(client):
    assert (await client.get("/api/v1/compare")).status_code == 422


@pytest.mark.parametrize(("query", "count"), [("feature_code=Bad!", 0),
                                              ("feature_code=", len([v for v in VALUES if v[0].split(".")[0] == "h1"])),
                                              ("feature_code=nope_nope", 0), ("feature_code=%00", 0)])  # fmt: skip
async def test_observations_odd_feature_code_filters_to_nothing_not_error(client, query, count):
    r = await client.get(f"/api/v1/hotels/{H1}/observations?{query}")

    assert r.status_code == 200 and len(r.json()) == count


async def test_summary_stars_only_from_known_value(client, seeded):
    """Звёзды из unknown/stale-значения не показываем (L7)."""
    from sqlalchemy import text

    async def put(status: str, value: str) -> None:
        async with seeded.begin() as conn:
            await conn.execute(
                text("insert into features (code, spec) values ('stars_official', '{}') on conflict do nothing")
            )
            await conn.execute(text("delete from feature_values where feature_code='stars_official'"))
            await conn.execute(
                text("insert into feature_values (unit_id, feature_code, value, status) values (:u, 'stars_official', "
                     "cast(:v as jsonb), :s)"), {"u": str(uid("h1.hotel")), "v": value, "s": status})  # fmt: skip

    await put("unknown", "4")
    assert (await client.get(f"/api/v1/hotels/{H1}")).json()["hotel"]["stars"] is None
    await put("known", "4")
    assert (await client.get(f"/api/v1/hotels/{H1}")).json()["hotel"]["stars"] == 4


async def test_observations_pagination_is_stable_and_validated(client):
    base = f"/api/v1/hotels/{H1}/observations"
    everything = (await client.get(base)).json()

    first = (await client.get(f"{base}?limit=2")).json()
    rest = (await client.get(f"{base}?limit=100&offset=2")).json()

    assert len(first) == 2 and [o["id"] for o in first + rest] == [o["id"] for o in everything]
    assert (await client.get(f"{base}?offset=99999")).json() == []
    for bad in ("limit=0", "limit=1001", "offset=-1"):
        assert (await client.get(f"{base}?{bad}")).status_code == 422


async def test_excluded_hotel_hidden_from_lists_but_open_by_link(client, seeded):
    """Пайплайн пометил дубликат/не-отель (hotel_source_links.raw.exclude): в списках и поиске его нет (M11)."""
    from sqlalchemy import text

    async with seeded.begin() as conn:
        await conn.execute(
            text("insert into hotel_source_links (hotel_id, source, source_id, raw) values (:h, 'osm', 'dup-test', "
                 "'{\"exclude\": {\"reason\": \"duplicate\"}}') on conflict do nothing"), {"h": str(H1)})  # fmt: skip

    listed = {h["id"] for h in (await client.get("/api/v1/hotels?limit=50")).json()}
    found = (await client.post("/api/v1/search", json={"query": "тихая сторона"})).json()["results"]

    assert str(H1) not in listed and all(r["hotel"]["id"] != str(H1) for r in found)
    assert (await client.get(f"/api/v1/hotels/{H1}")).status_code == 200


async def test_room_request_names_the_side_and_texts(client):
    body = (await client.get(f"/api/v1/hotels/{H1}/room-request?codes=quiet_side,pets_allowed")).json()

    assert (body["available"], body["side"], body["missing"]) == (True, "W", ["pets_allowed"])  # уровень отеля
    assert "on the quiet side of the building" in body["texts"]["en"] and set(body["texts"]) == {"en", "es", "ru"}
