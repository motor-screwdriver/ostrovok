import os
import shutil
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
import pytest_asyncio
from fixtures import seed
from odin_common.db.session import make_engine
from odin_common.db.testing import fresh_database
from odin_common.llm.fake import FakeLLM
from odin_common.settings import CommonSettings
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.bootstrap import build_container
from odin_api.interface.app import build_app

REPO = Path(__file__).resolve().parents[2]
REDIS_URL = os.environ.get("TEST_REDIS_URL", "redis://localhost:56379/14")


@pytest_asyncio.fixture(scope="session")
async def db_url() -> str:
    return await fresh_database("odin_test_backend")


@pytest_asyncio.fixture(scope="session")
async def engine(db_url: str) -> AsyncIterator[AsyncEngine]:
    eng = make_engine(db_url)
    yield eng
    await eng.dispose()


SLICE = (
    "sea_view",
    "sunset_view",
    "quiet_side",
    "walk_to_beach",
    "air_quality",
    "pets_allowed",
    "family_quiet",
    "kids_playground",
    "pediatric_hospital",
    "tourist_crowd",
    "construction_nearby",
)


@pytest.fixture(scope="session")
def slice_catalog(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Только признаки вертикального среза: тесты не должны ломаться от роста каталога."""
    target = tmp_path_factory.mktemp("catalog") / "features"
    target.mkdir()
    for code in SLICE:
        shutil.copy(REPO / "catalog" / "features" / f"{code}.yaml", target / f"{code}.yaml")
    return target


@pytest_asyncio.fixture
async def seeded(engine: AsyncEngine, slice_catalog: Path) -> AsyncEngine:
    await seed(engine, slice_catalog)
    return engine


@pytest_asyncio.fixture
async def redis_clean() -> AsyncIterator[None]:
    client: Redis = Redis.from_url(REDIS_URL)
    await client.flushdb()
    yield
    await client.flushdb()
    await client.aclose()


MakeClient = Callable[..., Any]


@pytest_asyncio.fixture
async def make_client(seeded: AsyncEngine, db_url: str, redis_clean: None) -> AsyncIterator[MakeClient]:
    """Фабрика клиентов: make_client(llm=FakeLLM(...), redis_url=..., mcp_url=...)."""
    opened: list[httpx.AsyncClient] = []

    def make(
        llm: FakeLLM | None = None,
        redis_url: str = REDIS_URL,
        mcp_url: str = "http://127.0.0.1:1",
        llm_mode: str = "replay",
        database_url: str | None = None,
        search_mode: str = "hybrid",
        explanation_mode: str = "facts",
    ) -> httpx.AsyncClient:
        settings = CommonSettings(
            database_url=database_url or db_url, redis_url=redis_url, mcp_url=mcp_url, llm_mode=llm_mode,
            openrouter_api_key="test" if llm_mode != "replay" else None, catalog_dir=REPO / "catalog",
            llm_provider="openrouter", search_mode=search_mode, explanation_mode=explanation_mode,
        )  # fmt: skip
        container = build_container(settings, llm=llm or FakeLLM())
        app = build_app(container, quality_metrics=False)
        client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")
        opened.append(client)
        return client

    yield make
    for c in opened:
        await c.aclose()


@pytest_asyncio.fixture
async def client(make_client: MakeClient) -> httpx.AsyncClient:
    c: httpx.AsyncClient = make_client()
    return c
