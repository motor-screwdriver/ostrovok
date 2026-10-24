from odin_common.db.service_tables import jobs, source_versions
from prometheus_client import generate_latest
from sqlalchemy import insert

from odin_api.infrastructure.db_metrics import refresh_db_metrics


async def test_refresh_db_metrics_exports_db_state(seeded):
    async with seeded.begin() as conn:
        await conn.execute(insert(source_versions).values(source="t_src", version="v7", meta={}))
        await conn.execute(insert(jobs).values(kind="t_kind", payload={}, idempotency_key="t-dead", status="dead"))

    await refresh_db_metrics(seeded)

    text = generate_latest().decode()
    assert 'odin_db_source_version_info{source="t_src",version="v7"} 1.0' in text
    assert 'odin_db_jobs_failed{kind="t_kind",status="dead"} 1.0' in text
    assert 'odin_db_open_conflicts{feature_code="pets_allowed"} 1.0' in text
    assert 'odin_db_source_age_seconds{source="t_src"}' in text and "odin_db_observations{source=" in text
