"""Явное пакетное заполнение одного признака. Сам worker не запускается.

uv run --directory agents python ../scripts/collection_batch.py breakfast --limit 20 [--after-unit-id UUID]
Следующий пакет запускает оператор/cron с возвращённым cursor. Максимум 100 юнитов за запуск.
"""

import argparse
import asyncio
import json
import uuid

from odin_agents.infrastructure.repo import PgRepo
from odin_common.catalog import unit_level
from odin_common.db.session import make_engine
from odin_common.db.tables import units
from odin_common.settings import CommonSettings
from sqlalchemy import select


async def main(code: str, limit: int, after: str | None) -> None:
    if not 1 <= limit <= 100:
        raise ValueError("limit должен быть от 1 до 100")
    cursor = uuid.UUID(after) if after else None
    engine = make_engine(CommonSettings().database_url)
    try:
        async with engine.begin() as conn:
            repo = PgRepo(conn)
            spec = await repo.get_spec(code)
            if spec is None:
                raise ValueError("признак отсутствует в каталоге")
            stmt = select(units.c.id).where(units.c.level == unit_level(spec.level)).order_by(units.c.id).limit(limit)
            if cursor:
                stmt = stmt.where(units.c.id > cursor)
            ids = list((await conn.execute(stmt)).scalars())
            created = 0
            for uid in ids:
                created += await repo.enqueue(
                    "fan_out",
                    {
                        "feature_code": code,
                        "spec_version": spec.version,
                        "unit_id": str(uid),
                    },
                    f"fanout:{code}:v{spec.version}:unit:{uid}",
                    200,
                )
        print(
            json.dumps(
                {
                    "units": len(ids),
                    "jobs": created,
                    "cursor": str(ids[-1]) if ids else after,
                    "may_have_more": len(ids) == limit,
                }
            )
        )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--after-unit-id")
    args = parser.parse_args()
    asyncio.run(main(args.code, args.limit, args.after_unit_id))
