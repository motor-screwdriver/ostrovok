from datetime import UTC, datetime
from uuid import uuid4

from fixtures import uid
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import observations

NOW = datetime(2026, 10, 25, 12, tzinfo=UTC)


async def fact(conn, unit, code, value):
    oid = uuid4()
    await conn.execute(
        observations.insert().values(
            id=oid,
            unit_id=uid(unit),
            feature_code=code,
            value=value,
            source="synthetic-independent",
            source_version="synthetic-v1",
            method="official_dataset",
            confidence=0.8,
            observed_at=NOW,
            evidence={"dataset": "synthetic", "url": "https://example.invalid/poc"},
            idempotency_key=str(oid),
        )
    )
    await conn.execute(
        fv.insert().values(
            unit_id=uid(unit), feature_code=code, value=value, confidence=0.8, status="known", observation_ids=[oid]
        )
    )
