"""Real API, synthetic facts: counts, ordering and saved-query refresh without new collection."""

from fixtures import uid
from odin_common.db.tables import features, jobs
from poc_helpers import fact
from sqlalchemy import func, select


async def test_partial_refresh_promotes_count_and_order(client, seeded):
    async with seeded.begin() as conn:
        for code, title, synonym in [
            ("breakfast", "Завтрак", "завтрак"),
            ("parking", "Парковка", "парковка"),
            ("pool", "Бассейн", "бассейн"),
        ]:
            await conn.execute(
                features.insert().values(
                    code=code,
                    spec={
                        "title_ru": title,
                        "level": "hotel",
                        "value_schema": {"type": "boolean"},
                        "query": {"synonyms_ru": [synonym]},
                    },
                )
            )
        await fact(conn, "h1.hotel", "breakfast", True)
        await fact(conn, "h2.hotel", "breakfast", True)
        await fact(conn, "h2.hotel", "parking", True)
    body = (await client.post("/api/v1/search", json={"query": "С завтраком, парковкой и бассейном"})).json()
    assert [(r["hotel"]["id"], r["matched_count"]) for r in body["results"]] == [
        (str(uid("h2")), 2),
        (str(uid("h1")), 1),
    ]
    assert all(r["total_conditions"] == 3 for r in body["results"])
    async with seeded.begin() as conn:
        before = (await conn.execute(select(func.count()).select_from(jobs))).scalar_one()
        await fact(conn, "h1.hotel", "parking", True)
        await fact(conn, "h1.hotel", "pool", True)
    updated = (await client.get("/api/v1/search/" + body["query_id"])).json()
    assert [r["matched_count"] for r in updated["results"]] == [3, 2]
    assert updated["results"][0]["hotel"]["id"] == str(uid("h1"))
    async with seeded.connect() as conn:
        assert (await conn.execute(select(func.count()).select_from(jobs))).scalar_one() == before
