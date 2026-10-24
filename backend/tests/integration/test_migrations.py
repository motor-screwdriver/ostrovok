"""Миграции применяются с нуля и откатываются; синхронизация catalog/features в таблицу features."""

import asyncio
from pathlib import Path

import pytest
from alembic import command
from odin_common.catalog import FeatureSpec
from odin_common.db.testing import ADMIN_URL
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from odin_api.infrastructure.catalog_sync import sync_catalog
from odin_api.migrate import alembic_config

pytestmark = pytest.mark.integration
URL = ADMIN_URL.rsplit("/", 1)[0] + "/odin_test_backend_migr"


async def _tables() -> set[str]:
    engine = create_async_engine(URL)
    async with engine.connect() as conn:
        rows = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'"
            )
        )
        names = {r[0] for r in rows}
    await engine.dispose()
    return names - {"spatial_ref_sys", "alembic_version"}


async def test_migrations_upgrade_from_scratch_then_downgrade_to_empty(monkeypatch):
    admin = create_async_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
    async with admin.connect() as conn:
        await conn.execute(text('DROP DATABASE IF EXISTS "odin_test_backend_migr" WITH (FORCE)'))
        await conn.execute(text('CREATE DATABASE "odin_test_backend_migr"'))
    await admin.dispose()
    monkeypatch.setenv("DATABASE_URL", URL)
    cfg = alembic_config()

    await asyncio.to_thread(command.upgrade, cfg, "head")
    created = await _tables()
    await asyncio.to_thread(command.downgrade, cfg, "base")
    left = await _tables()

    assert {"hotels", "units", "features", "observations", "feature_values", "jobs", "search_log"} <= created
    assert left == set()


SPEC = """\
code: demo_feature
title_ru: Демонстрационный
description_ru: Признак для проверки синхронизации каталога
group: access
level: hotel
ttl_days: 30
value_schema: {type: boolean}
"""


async def _sync(engine, directory: Path):
    async with engine.begin() as conn:
        return await sync_catalog(conn, directory)


async def test_sync_catalog_inserts_updates_and_keeps_agent_features(engine, tmp_path):
    async with engine.begin() as conn:
        await conn.execute(text("TRUNCATE features CASCADE"))
    (tmp_path / "demo_feature.yaml").write_text(SPEC, encoding="utf-8")

    first = await _sync(engine, tmp_path)
    again = await _sync(engine, tmp_path)
    (tmp_path / "demo_feature.yaml").write_text(SPEC.replace("ttl_days: 30", "ttl_days: 90"), encoding="utf-8")
    changed = await _sync(engine, tmp_path)

    assert (first["inserted"], again["unchanged"], changed["updated"]) == (["demo_feature"],) * 3
    async with engine.connect() as conn:
        row = (await conn.execute(text("SELECT version, spec FROM features WHERE code='demo_feature'"))).one()
    assert row.version == 2 and row.spec["ttl_days"] == 90 and row.spec["version"] == 2
    FeatureSpec.model_validate(row.spec)  # в БД лежит валидный FeatureSpec


async def test_sync_catalog_never_touches_agent_created_feature(engine, tmp_path):
    async with engine.begin() as conn:
        await conn.execute(text("TRUNCATE features CASCADE"))
        await conn.execute(
            text("INSERT INTO features(code, spec, version, status, created_by) VALUES ('demo_feature', '{\"x\": 1}', 7, "
                 "'experimental', 'agent')")
        )  # fmt: skip
    (tmp_path / "demo_feature.yaml").write_text(SPEC, encoding="utf-8")

    report = await _sync(engine, tmp_path)

    assert report["skipped"] == ["demo_feature"]
    async with engine.connect() as conn:
        row = (await conn.execute(text("SELECT version, spec FROM features"))).one()
    assert row.version == 7 and row.spec == {"x": 1}


async def test_sync_catalog_invalid_yaml_names_the_file(engine, tmp_path):
    (tmp_path / "broken.yaml").write_text("code: x\n", encoding="utf-8")

    with pytest.raises(ValueError, match=r"broken\.yaml"):
        await _sync(engine, tmp_path)


def test_real_catalog_directory_is_loadable():
    from odin_common.catalog import load_catalog

    assert len(load_catalog(Path(__file__).parents[3] / "catalog" / "features")) >= 6
