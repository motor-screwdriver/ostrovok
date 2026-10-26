"""Защита чтения старых значений: тип, evidence, симулятор и TTL проверяются даже при остановленном worker."""

from collections.abc import Sequence
from datetime import datetime
from types import SimpleNamespace
from typing import Any

from odin_common.db.evidence import unsafe_observations
from odin_common.db.tables import observations
from odin_common.feature_value import is_test_evidence, value_matches_schema
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_api.infrastructure.attestation import projection, statement_source


async def supporting(conn: AsyncConnection, rows: Sequence[Any]) -> dict[Any, Any]:
    ids = {i for r in rows for i in r.observation_ids}
    if not ids:
        return {}
    items = (await conn.execute(select(observations).where(observations.c.id.in_(ids)))).all()
    unsafe = await unsafe_observations(conn, items)
    return {r.id: SimpleNamespace(**{**r._mapping, "evidence": {"test": True}}) if r.id in unsafe else r for r in items}


def snapshot(r: Any, obs: dict[Any, Any], now: datetime) -> dict[str, Any]:
    schema = (r.spec or {}).get("value_schema") or {}
    evidence = [obs[i] for i in r.observation_ids if i in obs]
    unsafe = any(is_test_evidence(o.evidence or {}) for o in evidence)
    invalid = not value_matches_schema(r.value, schema)
    missing = not evidence or len(evidence) != len(r.observation_ids)
    if unsafe or invalid or missing:
        return _unknown("test_data" if unsafe else "invalid_type" if invalid else "unconfirmed")
    independent = [o for o in evidence if not statement_source(o) and o.value is not None]
    if not independent or r.status in {"unknown", "stale"}:
        if attested := projection(r, evidence, now):
            return attested
        if not independent:
            return {
                "value": None,
                "status": "unknown",
                "confidence": 0.0,
                "details": {"verification_status": "unknown"},
                "observation_ids": [],
            }
    status = r.status
    if status == "known" and r.next_check_at is not None and r.next_check_at <= now:
        status = "stale"
    return {
        "value": r.value,
        "details": {
            **(r.details or {}),
            "verification_status": (
                "conflict" if status == "conflict" else "independently_verified" if status == "known" else "unknown"
            ),
        },
        "confidence": r.confidence,
        "status": status,
        "observation_ids": [str(i) for i in r.observation_ids],
    }


def _unknown(reason: str) -> dict[str, Any]:
    return {
        "value": None,
        "details": {"knowledge_status": reason},
        "confidence": 0.0,
        "status": "unknown",
        "observation_ids": [],
    }
