"""Лента (рилсы): тот же поиск, но каждый отель несёт медиа — видео или до 10 фото."""

import pytest
from helpers import H1, H2, H5

pytestmark = pytest.mark.integration


async def test_reels_enriches_hotels_with_video_and_capped_photos(client):
    r = await client.post("/api/v1/search/reels", json={"query": "тихая сторона"})

    assert r.status_code == 200, r.text
    by_id = {x["hotel"]["id"]: x for x in r.json()["results"]}
    assert by_id[H2]["video_url"] == "https://img/h2.webm"
    assert [p["url"] for p in by_id[H2]["photos"]] == [f"https://img/h2_{i:02}.jpg" for i in range(10)]
    assert by_id[H1]["video_url"] is None  # у H1 одно фото: слайдшоу без видео
    assert [p["url"] for p in by_id[H1]["photos"]] == ["https://img/h1.jpg"]
    assert H5 not in by_id
    assert H5 in {r["hotel"]["id"] for r in r.json()["needs_verification"]}


async def test_reels_matches_and_explanations_same_as_search(client):
    plain = (await client.post("/api/v1/search", json={"query": "тихая сторона"})).json()
    reels = (await client.post("/api/v1/search/reels", json={"query": "тихая сторона"})).json()

    def comparable(body):
        return sorted(
            ({k: v for k, v in r.items() if k not in ("video_url", "photos")} for r in body["results"]),
            key=lambda r: r["hotel"]["id"],
        )

    # рилсы не меняют скоринг и объяснения; порядок меняет только подъём медиа-отелей вперёд
    assert comparable(reels) == comparable(plain)
