import pytest
from fakes import FakeCatalogStore

from odin_api.application.catalog import CatalogService, request_id_for
from odin_api.application.errors import NotFound

SPECS = {
    "quiet_side": {"code": "quiet_side", "title_ru": "Тихая сторона", "query": {"synonyms_ru": ["тихий", "тишина"]},
                   "value_schema": {"type": "boolean"}, "level": "facade"},
}  # fmt: skip


def service(job=None):
    store = FakeCatalogStore(SPECS, job)
    return CatalogService(store), store


async def test_request_feature_existing_by_synonym_is_reused_without_job():
    svc, store = service()

    out = await svc.request_feature("Хочу тишину")

    assert out == {"request_id": "existing-quiet_side", "reused": True, "feature_code": "quiet_side"}
    assert store.enqueued == []


async def test_request_feature_new_text_enqueues_one_job_idempotent_by_normalized_text():
    svc, store = service()

    a = await svc.request_feature("рядом зарядка для электромобиля")
    b = await svc.request_feature("  Рядом  ЗАРЯДКА для электромобиля ")

    assert a["reused"] is False and a["request_id"] == b["request_id"] == request_id_for(
        "РЯДОМ зарядка для электромобиля"
    )
    assert {e[0] for e in store.enqueued} == {a["request_id"]}


@pytest.mark.parametrize(
    ("job", "status", "reason"),
    [
        ({"status": "queued", "result": None, "last_error": None}, "creating", None),
        ({"status": "running", "result": {"status": "creating"}, "last_error": None}, "creating", None),
        ({"status": "dead", "result": None, "last_error": "boom"}, "rejected", "boom"),
        ({"status": "done", "result": {"status": "rejected", "reason": "нет данных для расчёта"}, "last_error": None},
         "rejected", "нет данных для расчёта"),
    ],
)  # fmt: skip
async def test_progress_maps_job_state_to_feature_status(job, status, reason):
    svc, _ = service(job)

    out = await svc.progress("nf-abc")

    assert (out["status"], out["reason"]) == (status, reason)


async def test_progress_computing_becomes_ready_when_all_collect_jobs_finished():
    job = {"status": "done", "result": {"status": "computing", "feature_code": "quiet_side"}, "last_error": None}
    svc, store = service(job)
    store.collect = {"total": 10, "done": 8, "failed": 2}

    out = await svc.progress("nf-abc")

    assert (out["status"], out["done"], out["failed"], out["total"], out["coverage"]) == ("ready", 8, 2, 10, 0.5)


async def test_progress_computing_stays_computing_while_jobs_pending():
    job = {"status": "done", "result": {"status": "computing", "feature_code": "quiet_side"}, "last_error": None}
    svc, store = service(job)
    store.collect = {"total": 10, "done": 3, "failed": 0}

    assert (await svc.progress("nf-abc"))["status"] == "computing"


@pytest.mark.parametrize("request_id", ["nf-missing", "bad id!", "x" * 80, "existing-nope", "existing-Bad"])
async def test_progress_unknown_or_malformed_request_is_not_found(request_id):
    svc, _ = service(job=None)

    with pytest.raises(NotFound):
        await svc.progress(request_id)


async def test_pending_without_create_flag_only_proposes():
    svc, store = service()

    out = await svc.pending(["рядом парк"], create=False)

    assert out[0]["status"] == "proposed" and out[0]["request_id"] is None and store.enqueued == []


async def test_feature_with_malformed_code_is_not_found():
    svc, _ = service()

    with pytest.raises(NotFound):
        await svc.feature("Bad Code!")


def test_search_request_does_not_create_features_by_default():
    from odin_api.interface.schemas import SearchRequest

    assert SearchRequest(query="отель недалеко").create_missing_features is False
