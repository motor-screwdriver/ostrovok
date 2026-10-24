from collections.abc import AsyncIterator, Iterator

import psycopg
import pytest
from odin_common.db.testing import fresh_database

from odin_data.bootstrap import Settings


@pytest.fixture
async def db_url() -> AsyncIterator[str]:
    yield (await fresh_database("odin_test_data")).replace("+asyncpg", "")


@pytest.fixture
def conn(db_url: str) -> Iterator[psycopg.Connection]:  # type: ignore[type-arg]
    with psycopg.connect(db_url) as c:
        yield c


@pytest.fixture
def settings(db_url: str, tmp_path) -> Settings:  # type: ignore[no-untyped-def]
    return Settings(database_url=db_url, data_dir=tmp_path)
