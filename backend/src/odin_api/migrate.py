"""`python -m odin_api.migrate`: alembic upgrade head + загрузка catalog/features в таблицу features."""

import asyncio
import os
from pathlib import Path

import structlog
from alembic import command
from alembic.config import Config
from odin_common.db.session import make_engine
from odin_common.logging import setup_logging
from odin_common.settings import CommonSettings

from odin_api.infrastructure.catalog_sync import sync_catalog

log = structlog.get_logger()


def alembic_config() -> Config:
    ini = Path(os.environ.get("ALEMBIC_INI", Path(__file__).resolve().parents[2] / "alembic.ini"))
    cfg = Config(str(ini))
    cfg.set_main_option("script_location", str(ini.parent / "migrations"))
    return cfg


async def sync(settings: CommonSettings) -> dict[str, list[str]]:
    engine = make_engine(settings.database_url, pool_size=1)
    try:
        async with engine.begin() as conn:
            return await sync_catalog(conn, settings.catalog_dir / "features", enqueue_new=True)
    finally:
        await engine.dispose()


def main() -> None:
    settings = CommonSettings()
    setup_logging("migrate", settings.log_level)
    os.environ["DATABASE_URL"] = settings.database_url  # alembic/env.py читает URL из окружения
    command.upgrade(alembic_config(), "head")
    log.info("migrations_applied")
    asyncio.run(sync(settings))


if __name__ == "__main__":
    main()
