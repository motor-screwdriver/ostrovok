"""Синхронизация catalog/features/*.yaml → таблица features (логика — в odin_common.catalog_sync).

Новые признаки вставляются; изменённый seed-признак получает version+1 и новую спецификацию;
признаки агента и человека (created_by != seed) не трогаем.
"""

from pathlib import Path

import structlog
from odin_common.catalog import load_catalog
from odin_common.catalog_sync import sync_specs
from sqlalchemy.ext.asyncio import AsyncConnection

log = structlog.get_logger()


async def sync_catalog(conn: AsyncConnection, directory: Path) -> dict[str, list[str]]:
    report = await sync_specs(conn, load_catalog(directory))
    log.info("catalog_synced", **{k: len(v) for k, v in report.items()})
    return report
