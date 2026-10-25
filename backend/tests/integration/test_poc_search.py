"""Demo 3: isolated synthetic breakfast/parking data, strict API and promotion on refresh."""

from fixtures import uid
from odin_common.db.tables import features, jobs
from poc_helpers import fact
from sqlalchemy import func, select


async def test_demo_3_three_confirmed_one_unknown_one_rejected_and_refresh_promotes(client, seeded):
    async with seeded.begin() as conn:
        for code, title, synonyms in [
            ("parking", "Парковка", ["парковка", "парковкой"]),
            ("breakfast", "Завтрак", ["завтрак", "завтраком"]),
        ]:
            await conn.execute(
                features.insert().values(
                    code=code,
                    spec={
                        "title_ru": title,
                        "level": "hotel",
                        "value_schema": {"type": "boolean"},
                        "query": {"synonyms_ru": synonyms},
                    },
                )
            )
        for h in ("h1", "h2", "h3", "h5"):
            await fact(conn, f"{h}.hotel", "parking", h != "h5")
            await fact(conn, f"{h}.hotel", "breakfast", True)
    response = await client.post("/api/v1/search", json={"query": "Только с завтраком и только с парковкой"})
    assert response.status_code == 200
    body = response.json()
    assert len(body["results"]) == 3 and len(body["needs_verification"]) == 1
    assert {r["hotel"]["id"] for r in body["results"]} == {str(uid(h)) for h in ("h1", "h2", "h3")}
    assert body["needs_verification"][0]["hotel"]["id"] == str(uid("h4"))
    async with seeded.begin() as conn:
        before = (await conn.execute(select(func.count()).select_from(jobs))).scalar_one()
        await fact(conn, "h4.hotel", "parking", True)
        await fact(conn, "h4.hotel", "breakfast", True)
    refreshed = (await client.get("/api/v1/search/" + body["query_id"])).json()
    assert len(refreshed["results"]) == 4 and refreshed["needs_verification"] == []
    async with seeded.connect() as conn:
        assert (await conn.execute(select(func.count()).select_from(jobs))).scalar_one() == before


async def test_api_rejects_request_limit_above_fifteen(client):
    response = await client.post("/api/v1/search", json={"query": "Тихая сторона", "limit": 16})
    assert response.status_code == 422
