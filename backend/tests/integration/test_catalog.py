import pytest
from odin_common.db.service_tables import jobs
from sqlalchemy import select

pytestmark = pytest.mark.integration


async def test_list_features_has_specs_and_coverage_from_feature_values(client):
    body = (await client.get("/api/v1/catalog/features")).json()

    by_code = {f["spec"]["code"]: f for f in body}
    assert set(by_code) == {"air_quality", "pets_allowed", "quiet_side", "sea_view", "sunset_view", "walk_to_beach"}
    # quiet_side — уровень фасада: 4 фасадных юнита, у всех известное значение
    assert by_code["quiet_side"]["coverage"] == {"units_total": 4, "known": 4, "unknown": 0, "conflict": 0, "stale": 0}
    # pets_allowed — на отеле: 5 юнитов отеля; known h1,h2; conflict h4; без значений h3,h5
    assert by_code["pets_allowed"]["coverage"] == {
        "units_total": 5,
        "known": 2,
        "unknown": 2,
        "conflict": 1,
        "stale": 0,
    }
    assert by_code["walk_to_beach"]["coverage"]["stale"] == 1
    assert by_code["pets_allowed"]["spec"]["version"] == 1 and by_code["pets_allowed"]["spec"]["created_by"] == "seed"


async def test_get_feature_returns_single_info(client):
    body = (await client.get("/api/v1/catalog/features/sunset_view")).json()

    assert body["spec"]["code"] == "sunset_view" and body["coverage"]["known"] == 2


@pytest.mark.parametrize("code", ["nope_feature", "Bad Code", "a", "x" * 60])
async def test_get_feature_unknown_or_malformed_code_is_404(client, code):
    r = await client.get(f"/api/v1/catalog/features/{code}")

    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"


async def test_create_feature_existing_by_synonym_is_reused(client, seeded):
    r = await client.post("/api/v1/catalog/features", json={"text": "хочу тишину"})

    assert r.status_code == 202
    assert r.json() == {"request_id": "existing-quiet_side", "reused": True, "feature_code": "quiet_side"}
    async with seeded.connect() as conn:
        assert (await conn.execute(select(jobs))).all() == []


async def test_create_feature_new_text_enqueues_new_feature_job_once(client, seeded):
    a = await client.post("/api/v1/catalog/features", json={"text": "рядом зарядка для электромобиля"})
    b = await client.post("/api/v1/catalog/features", json={"text": "Рядом  зарядка для электромобиля"})

    assert a.status_code == b.status_code == 202 and a.json()["reused"] is False
    assert a.json()["request_id"] == b.json()["request_id"]
    async with seeded.connect() as conn:
        rows = (await conn.execute(select(jobs.c.kind, jobs.c.priority, jobs.c.idempotency_key))).all()
    assert rows == [("new_feature", 10, f"newfeat:{a.json()['request_id']}")]


@pytest.mark.parametrize("payload", [{}, {"text": "аб"}, {"text": "  аб  "}, {"text": "x" * 301}, {"text": "a\x00\x00c"},
                                     {"text": "abc", "extra": 1}])  # fmt: skip
async def test_create_feature_invalid_text_is_422(client, payload):
    assert (await client.post("/api/v1/catalog/features", json=payload)).status_code == 422


async def _new_request(client):
    return (await client.post("/api/v1/catalog/features", json={"text": "рядом зарядка для электромобиля"})).json()[
        "request_id"
    ]


async def test_feature_request_progress_follows_job_and_collect_jobs(client, seeded):
    rid = await _new_request(client)

    created = (await client.get(f"/api/v1/catalog/requests/{rid}")).json()
    async with seeded.begin() as conn:
        await conn.execute(
            jobs.update().where(jobs.c.kind == "new_feature").values(
                status="done", result={"status": "computing", "feature_code": "sea_view"})
        )  # fmt: skip
        for i, status in enumerate(["done", "done", "failed", "queued"]):
            await conn.execute(jobs.insert().values(kind="collect", payload={"feature_code": "sea_view", "n": i},
                                                    idempotency_key=f"c{i}", status=status))  # fmt: skip
    running = (await client.get(f"/api/v1/catalog/requests/{rid}")).json()

    assert created["status"] == "creating" and created["total"] == 0
    assert (running["status"], running["total"], running["done"], running["failed"]) == ("computing", 4, 2, 1)
    assert running["spec"]["code"] == "sea_view" and 0 <= running["coverage"] <= 1


async def test_feature_request_rejected_job_exposes_reason(client, seeded):
    rid = await _new_request(client)
    async with seeded.begin() as conn:
        await conn.execute(
            jobs.update().values(status="done", result={"status": "rejected", "reason": "нет инструмента"})
        )

    body = (await client.get(f"/api/v1/catalog/requests/{rid}")).json()

    assert body["status"] == "rejected" and body["reason"] == "нет инструмента"


async def test_feature_request_for_reused_feature_is_ready(client):
    body = (await client.get("/api/v1/catalog/requests/existing-quiet_side")).json()

    assert body["status"] == "ready" and body["feature_code"] == "quiet_side" and body["coverage"] == 1.0


@pytest.mark.parametrize("rid", ["nf-0000000000000000", "existing-nope", "bad id"])
async def test_feature_request_unknown_is_404(client, rid):
    assert (await client.get(f"/api/v1/catalog/requests/{rid}")).status_code == 404
