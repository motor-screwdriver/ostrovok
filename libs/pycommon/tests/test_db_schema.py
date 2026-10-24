import pytest
from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import create_async_engine

from odin_common.db.tables import metadata
from odin_common.db.testing import fresh_database

pytestmark = pytest.mark.integration


async def test_fresh_database_when_created_then_has_all_tables() -> None:
    engine = create_async_engine(await fresh_database("odin_test_common"))
    async with engine.connect() as conn:
        names = await conn.run_sync(lambda c: set(inspect(c).get_table_names()))
    await engine.dispose()
    assert set(metadata.tables) <= names
