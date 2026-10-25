"""Проверка происхождения составных фактов: тестовый ответ не становится реальным через наследование."""

import uuid
from collections.abc import Sequence
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_common.db.tables import hotelier_questions, observations
from odin_common.feature_value import is_test_evidence


def references(evidence: dict[str, Any]) -> set[uuid.UUID]:
    raw = [c.get("observation_id") for c in evidence.get("claims", [])]
    raw += [i for p in evidence.get("parts", []) for i in p.get("observation_ids", [])]
    raw += evidence.get("derived_from", {}).get("observation_ids", [])
    return {uuid.UUID(str(i)) for i in raw if i}


async def unsafe_observations(conn: AsyncConnection, rows: Sequence[Any]) -> set[uuid.UUID]:
    records = {r.id: r for r in rows}
    graph: dict[uuid.UUID, set[uuid.UUID]] = {}
    unsafe: set[uuid.UUID] = set()
    # ponytail: максимум 8 уровней составных фактов; превышение даёт unknown, затем нужен аудит графа.
    for _ in range(8):
        for oid, row in records.items():
            if oid not in graph:
                try:
                    graph[oid] = references(row.evidence or {})
                except (ValueError, TypeError, AttributeError):
                    graph[oid] = set()
                    unsafe.add(oid)
        missing = {i for refs in graph.values() for i in refs} - records.keys()
        if not missing:
            break
        found = {
            r.id: r for r in (await conn.execute(select(observations).where(observations.c.id.in_(missing)))).all()
        }
        if not found:
            break
        records.update(found)
    unsafe |= {oid for oid, row in records.items() if is_test_evidence(row.evidence or {})}
    unsafe |= await test_questions(conn, records)
    unsafe |= {oid for oid, refs in graph.items() if not refs <= graph.keys()}
    return propagate(unsafe, graph)


async def test_questions(conn: AsyncConnection, records: dict[uuid.UUID, Any]) -> set[uuid.UUID]:
    links = {}
    for oid, row in records.items():
        evidence = row.evidence or {}
        qid = evidence.get("rooms_facing_question_id") or evidence.get("question_id")
        if qid:
            try:
                links[oid] = uuid.UUID(str(qid))
            except ValueError:
                continue
    if not links:
        return set()
    stmt = select(hotelier_questions.c.id, hotelier_questions.c.answered_by).where(
        hotelier_questions.c.id.in_(set(links.values()))
    )
    tests = {r.id for r in (await conn.execute(stmt)).all() if r.answered_by in {"test", "simulator"}}
    return {oid for oid, qid in links.items() if qid in tests}


def propagate(unsafe: set[uuid.UUID], graph: dict[uuid.UUID, set[uuid.UUID]]) -> set[uuid.UUID]:
    while True:
        more = {oid for oid, refs in graph.items() if refs & unsafe} - unsafe
        if not more:
            return unsafe
        unsafe |= more
