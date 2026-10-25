"""Точечное исправление известного теста Hotel Actual. По умолчанию только аудит.

uv run --directory agents python ../scripts/repair_stroller_test.py [--apply]
DATABASE_URL задаётся явно; worker должен быть остановлен. Никаких MCP/LLM-вызовов.
"""

import argparse
import asyncio
import json
import uuid
from typing import Any

from odin_agents.domain.fold import fold
from odin_agents.infrastructure.files import load_trust
from odin_agents.infrastructure.repo import PgRepo
from odin_agents.settings import find_dir
from odin_common.clock import SystemClock
from odin_common.db import tables as t
from odin_common.db.session import make_engine
from odin_common.settings import CommonSettings
from sqlalchemy import select, text, update

OBS = uuid.UUID("a1897ace-567a-43e6-8fd5-359b0e1844db")
UNIT = uuid.UUID("efeb6bf1-8b59-59f2-b0e3-f24aadc17ac8")
QUESTION = uuid.UUID("5f9462c8-7375-42a5-829b-363c62bce39f")
CODE = "stroller_storage_room"
REPAIR = "architecture_boolean_test_v1"
KINDS = {
    239877: "verify",
    239879: "fan_out",
    239880: "collect",
    239881: "verify",
    239882: "ask_hotelier",
    239883: "simulate_hotelier",
    239884: "hotelier_answer",
    239885: "verify",
}


async def inspect(conn: Any) -> tuple[Any, Any, list[Any]]:
    obs = (await conn.execute(select(t.observations).where(t.observations.c.id == OBS))).one()
    question = (await conn.execute(select(t.hotelier_questions).where(t.hotelier_questions.c.id == QUESTION))).one()
    assert (obs.unit_id, obs.feature_code) == (UNIT, CODE)
    assert obs.evidence["question_id"] == str(QUESTION)
    assert obs.evidence["quote"] == question.answer_text
    assert question.unit_id == UNIT and question.feature_code == CODE
    jobs = list((await conn.execute(select(t.jobs).where(t.jobs.c.id.in_(KINDS)).order_by(t.jobs.c.id))).all())
    assert {r.id: r.kind for r in jobs} == KINDS
    assert all(r.status in {"queued", "done"} for r in jobs)
    deps = (
        await conn.execute(
            text("SELECT id FROM observations WHERE id != :id AND evidence::text LIKE :ref"),
            {"id": OBS, "ref": f"%{OBS}%"},
        )
    ).all()
    values = (
        await conn.execute(
            select(t.feature_values.c.unit_id, t.feature_values.c.feature_code).where(
                t.feature_values.c.observation_ids.contains([OBS])
            )
        )
    ).all()
    assert not deps and all((r.unit_id, r.feature_code) == (UNIT, CODE) for r in values), "есть зависимые факты"
    return obs, question, jobs


async def repair(conn: Any, obs: Any, question: Any, jobs: list[Any]) -> None:
    if obs.evidence.get("repair") == REPAIR:
        return
    repo = PgRepo(conn)
    spec = await repo.get_spec(CODE)
    assert spec is not None and spec.value_schema.type == "boolean" and not spec.tool_hints
    assert isinstance(obs.value, str) and obs.value.startswith("Да, у нас есть отдельная запираемая комната")
    evidence = {
        **obs.evidence,
        "test": True,
        "repair": REPAIR,
        "original_value": obs.value,
    }
    await conn.execute(update(t.observations).where(t.observations.c.id == OBS).values(value=True, evidence=evidence))
    context = {**question.context, "repair": REPAIR, "original_parsed": question.parsed}
    await conn.execute(
        update(t.hotelier_questions)
        .where(t.hotelier_questions.c.id == QUESTION)
        .values(status="open", answered_by="test", context=context)
    )
    current = await repo.get_value(str(UNIT), CODE)
    assert current is not None and current.observation_ids == [str(OBS)]
    folded = fold(
        await repo.observations(str(UNIT), CODE),
        tolerance=spec.value_schema.tolerance,
        ttl_days=spec.ttl_days,
        trust=load_trust(find_dir("CATALOG_DIR", "catalog")),
        now=SystemClock().now(),
    )
    await repo.save_value(str(UNIT), CODE, folded, current.version + 1, history=True)
    await reconcile(conn, jobs)


async def reconcile(conn: Any, jobs: list[Any]) -> None:
    breakfast = (
        await conn.execute(
            select(t.feature_values).where(
                t.feature_values.c.unit_id == UNIT,
                t.feature_values.c.feature_code == "breakfast",
            )
        )
    ).one()
    assert breakfast.status == "known" and breakfast.value is True and breakfast.observation_ids
    for job in jobs:
        p = job.payload
        assert p.get("unit_id") == str(UNIT) or p.get("question_id") == str(QUESTION)
        assert p.get("feature_code", CODE) in {CODE, "breakfast"}
        result = {
            "reconciled": REPAIR,
            "reason": "ручной тест уже выполнен; исходные факты и evidence сохранены",
        }
        if job.id == 239883:
            result["skipped"] = "ручной тестовый ответ запрещено заменять симулятором"
        await conn.execute(
            update(t.jobs)
            .where(t.jobs.c.id == job.id, t.jobs.c.status == "queued")
            .values(
                status="done",
                result=result,
                locked_by=None,
                updated_at=SystemClock().now(),
            )
        )


async def main(apply: bool) -> None:
    engine = make_engine(CommonSettings().database_url)
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE"))
            running = (await conn.execute(select(t.jobs.c.id).where(t.jobs.c.status == "running").limit(1))).first()
            assert running is None, "сначала остановите workers"
            obs, question, jobs = await inspect(conn)
            if apply:
                await repair(conn, obs, question, jobs)
            print(
                json.dumps(
                    {
                        "apply": apply,
                        "observation_id": str(OBS),
                        "queue_ids": [r.id for r in jobs],
                        "already_repaired": obs.evidence.get("repair") == REPAIR,
                    },
                    ensure_ascii=False,
                )
            )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    asyncio.run(main(parser.parse_args().apply))
