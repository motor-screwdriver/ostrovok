"""Read-only аудит очереди перед включением профиля collection; ничего не исполняет и не удаляет."""

import asyncio
import json

from odin_common.db.session import make_engine
from odin_common.settings import CommonSettings
from sqlalchemy import text

QUERIES = {
    "depth": "SELECT kind,status,count(*) AS count FROM jobs GROUP BY kind,status ORDER BY kind,status",
    "pending": "SELECT id,kind,status,payload,idempotency_key FROM jobs WHERE status IN ('queued','running') "
    "ORDER BY id LIMIT 100",
    "unscoped_fanout": "SELECT count(*) AS count FROM jobs WHERE kind='fan_out' AND status='queued' AND NOT "
    "payload ? 'unit_id' AND NOT payload ? 'hotel_ids'",
    "manual_answer_duplicates": "SELECT j.id,q.id AS question_id,o.id AS observation_id FROM jobs j JOIN "
    "hotelier_questions q ON q.id::text=j.payload->>'question_id' JOIN observations "
    "o ON o.evidence->>'question_id'=q.id::text WHERE j.kind='hotelier_answer' AND "
    "j.status='queued'",
    "invalid_boolean": "SELECT o.id,o.feature_code,jsonb_typeof(o.value) AS type FROM observations o JOIN "
    "features f ON f.code=o.feature_code WHERE f.spec->'value_schema'->>'type'='boolean' AND "
    "jsonb_typeof(o.value) NOT IN ('boolean','null') LIMIT 100",
    "test_observations": "SELECT evidence->>'answered_by' AS answered_by,count(*) AS count FROM observations "
    "WHERE evidence->>'answered_by' IN ('test','simulator') OR evidence->>'test'='true' "
    "GROUP BY 1",
}


async def main() -> None:
    engine = make_engine(CommonSettings().database_url)
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SET TRANSACTION READ ONLY"))
            result = {
                name: [dict(r) for r in (await conn.execute(text(sql))).mappings()] for name, sql in QUERIES.items()
            }
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
