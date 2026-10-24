import asyncio
import uuid
from datetime import UTC, datetime

import pytest
import pytest_asyncio
import structlog
from fakes import CATALOG
from odin_common.catalog import FeatureSpec
from odin_common.clock import FixedClock
from odin_common.db import tables as t
from odin_common.db.session import make_engine
from odin_common.db.testing import fresh_database
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert

from odin_agents.infrastructure.files import load_specs

NOW = datetime(2026, 10, 1, 12, tzinfo=UTC)


@pytest.fixture(autouse=True)
def _reset_logging():
    yield
    structlog.reset_defaults()  # CLI-тесты перенастраивают structlog на захваченный pytest-ом stderr


@pytest.fixture(scope="session")
def db_url() -> str:
    return asyncio.run(fresh_database("odin_test_agents"))


@pytest_asyncio.fixture
async def engine(db_url):
    eng = make_engine(db_url, pool_size=10)
    async with eng.begin() as conn:
        names = ", ".join(
            tb.name for tb in t.metadata.sorted_tables if tb.schema is None and tb.name not in ("spatial_ref_sys",)
        )
        await conn.execute(text(f"TRUNCATE {names} RESTART IDENTITY CASCADE"))
    yield eng
    await eng.dispose()


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(NOW)


async def put_specs(engine, *codes: str) -> dict[str, FeatureSpec]:
    specs = {s.code: s for s in load_specs(CATALOG) if s.code in codes}
    async with engine.begin() as conn:
        for s in specs.values():
            await conn.execute(
                insert(t.features).values(code=s.code, spec=s.model_dump(mode="json"), version=s.version)
            )
    return specs


async def put_hotel(engine, name: str = "Hotel Mar", facades: tuple[str, ...] = ("W",)) -> tuple[str, dict[str, str]]:
    """→ (hotel_id, {"hotel": unit_id, "W": unit_id, ...})."""
    hid = uuid.uuid4()
    units = {"hotel": uuid.uuid4(), **{f: uuid.uuid4() for f in facades}}
    async with engine.begin() as conn:
        await conn.execute(
            text(
                "INSERT INTO hotels (id, name, lat, lon, geom) VALUES (:i, :n, 41.38, 2.19, ST_SetSRID(ST_MakePoint(430000, 4582000), 25831))"
            ),
            {"i": hid, "n": name},
        )
        for key, uid in units.items():
            await conn.execute(
                insert(t.units).values(
                    id=uid,
                    hotel_id=hid,
                    level="hotel" if key == "hotel" else "facade",
                    facade_side=None if key == "hotel" else key,
                    label="отель" if key == "hotel" else f"фасад {key}",
                )
            )
    return str(hid), {k: str(v) for k, v in units.items()}
