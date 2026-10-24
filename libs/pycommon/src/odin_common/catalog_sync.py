"""Синхронизация YAML-каталога → таблица features (единая реализация для api-миграции и агентов).

Новая спецификация вставляется; изменённый seed-признак получает version+1 (кэш плана сбрасывается);
признаки агента и человека (created_by != seed) не трогаем.
"""

from typing import Any, Literal

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_common.catalog import FeatureSpec
from odin_common.db.tables import features

Outcome = Literal["inserted", "updated", "unchanged", "skipped"]


def _body(spec: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in spec.items() if k != "version"}


def _dump(spec: FeatureSpec, version: int) -> dict[str, Any]:
    return {**spec.model_dump(mode="json"), "version": version}


async def sync_spec(conn: AsyncConnection, spec: FeatureSpec) -> Outcome:
    row = (
        await conn.execute(
            select(features.c.spec, features.c.version, features.c.created_by).where(features.c.code == spec.code)
        )
    ).first()
    if row is None:
        res = await conn.execute(
            insert(features)
            .values(
                code=spec.code,
                spec=_dump(spec, spec.version),
                version=spec.version,
                status=spec.status,
                created_by=spec.created_by,
            )
            .on_conflict_do_nothing(index_elements=["code"])
        )
        return "inserted" if res.rowcount == 1 else "unchanged"
    if row.created_by != "seed":
        return "skipped"
    if _body(row.spec) == _body(_dump(spec, row.version)):
        return "unchanged"
    version = row.version + 1
    await conn.execute(
        update(features)
        .where(features.c.code == spec.code)
        .values(
            spec=_dump(spec, version),
            version=version,
            status=spec.status,
            plan=None,
            plan_version=None,
            updated_at=func.now(),
        )
    )
    return "updated"


async def sync_specs(conn: AsyncConnection, specs: list[FeatureSpec]) -> dict[str, list[str]]:
    report: dict[str, list[str]] = {"inserted": [], "updated": [], "unchanged": [], "skipped": []}
    for spec in specs:
        report[await sync_spec(conn, spec)].append(spec.code)
    return report
