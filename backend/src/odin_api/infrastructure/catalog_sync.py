"""Синхронизация catalog/features/*.yaml → таблица features (логика — в odin_common.catalog_sync).

Новые признаки вставляются; изменённый seed-признак получает version+1 и новую спецификацию;
признаки агента и человека (created_by != seed) не трогаем.
"""

from pathlib import Path

import structlog
from odin_common.catalog import load_catalog
from odin_common.catalog_sync import sync_specs
from odin_common.db.service_tables import jobs
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncConnection

log = structlog.get_logger()


async def sync_catalog(conn: AsyncConnection, directory: Path, *, enqueue_new: bool = False) -> dict[str, list[str]]:
    report = await sync_specs(conn, load_catalog(directory))
    for code in report["inserted"] if enqueue_new else []:
        # Новый seed-признак должен считаться и при запуске из готового демо-дампа.
        stmt = insert(jobs).values(
            kind="fan_out",
            payload={"feature_code": code, "all_units": True},
            idempotency_key=f"catalog-seed:{code}",
            priority=10,
        )
        await conn.execute(stmt.on_conflict_do_nothing(index_elements=["idempotency_key"]))
    log.info("catalog_synced", **{k: len(v) for k, v in report.items()})
    return report
