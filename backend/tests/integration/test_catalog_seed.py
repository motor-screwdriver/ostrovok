from pathlib import Path
from shutil import copyfile

import pytest
from odin_common.db.service_tables import jobs
from sqlalchemy import select

from odin_api.infrastructure.catalog_sync import sync_catalog

pytestmark = pytest.mark.integration


async def test_new_catalog_feature_is_collected_once_for_all_hotels(seeded, tmp_path):
    source = Path(__file__).resolve().parents[3] / "catalog/features/ev_charging_nearby.yaml"
    copyfile(source, tmp_path / source.name)
    async with seeded.begin() as conn:
        first = await sync_catalog(conn, tmp_path, enqueue_new=True)
        second = await sync_catalog(conn, tmp_path, enqueue_new=True)
        queued = (await conn.execute(select(jobs).where(jobs.c.kind == "fan_out"))).mappings().all()

    assert first["inserted"] == ["ev_charging_nearby"]
    assert second["inserted"] == []
    assert len(queued) == 1
    assert queued[0]["payload"] == {"feature_code": "ev_charging_nearby", "all_units": True}
