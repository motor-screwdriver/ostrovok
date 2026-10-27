"""PgRepo: реализация порта Repo на SQLAlchemy Core. Один объект = одна транзакция (см. make_uow)."""

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any

from odin_common.catalog import FeatureSpec, unit_level
from odin_common.catalog_sync import sync_spec
from odin_common.db import tables as t
from odin_common.db.evidence import unsafe_observations
from odin_common.db.job_guard import collection_active
from sqlalchemy import func, select, text, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from odin_agents.application.ports import CurrentValue, NewObs, Repo, Unit, UnitOfWork
from odin_agents.domain.fold import Folded, Obs
from odin_agents.domain.rooms import room_unit
from odin_agents.infrastructure import repo_refresh as refresh


def _u(x: str | uuid.UUID) -> uuid.UUID:
    return x if isinstance(x, uuid.UUID) else uuid.UUID(x)


def _unit(r: Any) -> Unit:
    return Unit(str(r.id), str(r.hotel_id), r.level, r.label, r.facade_side)


def _spec_json(spec: FeatureSpec) -> dict[str, Any]:
    return spec.model_dump(mode="json")


class PgRepo:
    def __init__(self, conn: AsyncConnection, max_attempts: int = 5) -> None:
        self.c, self.max_attempts = conn, max_attempts

    # ---- признаки ----
    async def list_specs(self) -> list[FeatureSpec]:
        rows = (await self.c.execute(select(t.features.c.spec, t.features.c.version).order_by(t.features.c.code))).all()
        return [FeatureSpec.model_validate({**r.spec, "version": r.version}) for r in rows]

    async def get_spec(self, code: str) -> FeatureSpec | None:
        r = (
            await self.c.execute(select(t.features.c.spec, t.features.c.version).where(t.features.c.code == code))
        ).first()
        return None if r is None else FeatureSpec.model_validate({**r.spec, "version": r.version})

    async def get_plan(self, code: str, version: int) -> list[dict[str, Any]] | None:
        f = t.features
        r = (await self.c.execute(select(f.c.plan).where(f.c.code == code, f.c.plan_version == version))).first()
        return None if r is None or r.plan is None else list(r.plan)

    async def save_plan(self, code: str, version: int, plan: list[dict[str, Any]]) -> None:
        await self.c.execute(
            update(t.features).where(t.features.c.code == code).values(plan=plan, plan_version=version)
        )

    async def insert_feature(self, spec: FeatureSpec) -> bool:
        stmt = insert(t.features).values(
            code=spec.code, spec=_spec_json(spec), version=spec.version, status=spec.status, created_by=spec.created_by
        )
        res = await self.c.execute(stmt.on_conflict_do_nothing(index_elements=["code"]))
        return res.rowcount == 1

    async def sync_feature(self, spec: FeatureSpec) -> bool:
        """YAML-каталог → features (общая реализация odin_common). True — вставлена или обновлена."""
        return await sync_spec(self.c, spec) in ("inserted", "updated")

    # ---- юниты ----
    async def get_unit(self, unit_id: str) -> Unit | None:
        await self.c.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"), {"key": unit_id})
        r = (await self.c.execute(select(t.units).where(t.units.c.id == _u(unit_id)))).first()
        return None if r is None else _unit(r)

    async def hotel_units(self, hotel_id: str) -> list[Unit]:
        rows = await self.c.execute(select(t.units).where(t.units.c.hotel_id == _u(hotel_id)).order_by(t.units.c.label))
        return [_unit(r) for r in rows]

    async def unit_ids(self, level: str, limit: int | None = 20) -> list[str]:
        rows = await self.c.execute(
            select(t.units.c.id).where(t.units.c.level == unit_level(level)).order_by(t.units.c.id).limit(limit)
        )
        return [str(r.id) for r in rows]

    async def add_room_units(self, hotel_id: str, facade_side: str | None, rooms: list[str]) -> int:
        """Дедуп на уровне SQL (уникальный индекс uq_units_room_label): параллельные ответы не создадут дублей."""
        rows = [
            {"hotel_id": _u(hotel_id), "level": "room", "facade_side": facade_side, **room_unit(n)}
            for n in dict.fromkeys(rooms)
        ]
        if not rows:
            return 0
        stmt = (
            insert(t.units)
            .values(rows)
            .on_conflict_do_nothing(index_elements=["hotel_id", "label"], index_where=text("level = 'room'"))
        )
        return len((await self.c.execute(stmt.returning(t.units.c.id))).all())

    # ---- наблюдения и значения ----
    async def insert_observation(self, obs: NewObs) -> bool:
        stmt = insert(t.observations).values(
            unit_id=_u(obs.unit_id),
            feature_code=obs.feature_code,
            value=obs.value,
            details=obs.details,
            source=obs.source,
            source_version=obs.source_version,
            method=obs.method,
            confidence=obs.confidence,
            evidence=obs.evidence,
            observed_at=obs.observed_at,
            job_id=obs.job_id,
            idempotency_key=obs.idempotency_key,
        )
        res = await self.c.execute(stmt.on_conflict_do_nothing(index_elements=["idempotency_key"]))
        return res.rowcount == 1

    async def observations(self, unit_id: str, code: str) -> list[Obs]:
        o = t.observations
        rows = await self.c.execute(
            select(o, t.features.c.version.label("spec_version"), t.features.c.updated_at.label("spec_updated_at"))
            .join(t.features, t.features.c.code == o.c.feature_code)
            .where(o.c.unit_id == _u(unit_id), o.c.feature_code == code)
            .order_by(o.c.observed_at, o.c.id)
        )
        items = rows.all()
        unsafe = await unsafe_observations(self.c, items)
        return [refresh.observation_row(r) for r in items if r.id not in unsafe]

    async def record_verification(self, observation_id: str, proof: dict[str, Any]) -> None:
        await refresh.record_verification(self.c, _u(observation_id), proof)

    async def last_observation_at(self, unit_id: str, code: str) -> str:
        o = t.observations
        q = select(func.max(o.c.created_at)).where(o.c.unit_id == _u(unit_id), o.c.feature_code == code)
        last = (await self.c.execute(q)).scalar()
        return "" if last is None else last.isoformat()

    async def get_value(self, unit_id: str, code: str) -> CurrentValue | None:
        v = t.feature_values
        r = (await self.c.execute(select(v).where(v.c.unit_id == _u(unit_id), v.c.feature_code == code))).first()
        if r is None:
            return None
        return CurrentValue(
            r.value, r.details, r.status, r.version, r.confidence, r.conflict, [str(i) for i in r.observation_ids]
        )

    async def save_value(self, unit_id: str, code: str, folded: Folded, version: int, history: bool) -> None:
        row = {
            "unit_id": _u(unit_id),
            "feature_code": code,
            "value": folded.value,
            "details": folded.details,
            "confidence": folded.confidence,
            "status": folded.status,
            "has_conflict": folded.has_conflict,
            "conflict": folded.conflict,
            "observation_ids": [_u(i) for i in folded.observation_ids],
            "next_check_at": folded.next_check_at,
            "version": version,
        }
        stmt = insert(t.feature_values).values(**row)
        upd = {k: v for k, v in row.items() if k not in ("unit_id", "feature_code")} | {"updated_at": func.now()}
        await self.c.execute(stmt.on_conflict_do_update(index_elements=["unit_id", "feature_code"], set_=upd))
        if history:
            await self._history(_u(unit_id), code, folded.value, folded.details, folded.confidence, folded.status)

    async def _history(  # noqa: PLR0917
        self, unit: uuid.UUID, code: str, value: Any, details: Any, conf: float, status: str
    ) -> None:
        await self.c.execute(
            insert(t.feature_value_history).values(
                unit_id=unit, feature_code=code, value=value, details=details, confidence=conf, status=status
            )
        )

    async def mark_stale(self, now: datetime) -> list[tuple[str, str]]:
        return await refresh.mark_stale(self.c, now)

    async def value_pairs(self) -> list[tuple[str, str]]:
        v = t.feature_values
        rows = await self.c.execute(select(v.c.unit_id, v.c.feature_code).order_by(v.c.unit_id, v.c.feature_code))
        return [(str(r.unit_id), r.feature_code) for r in rows]

    async def due_unknown(self, now: datetime) -> list[tuple[str, str]]:
        return await refresh.due_unknown(self.c, now)

    async def outdated_by_source(self) -> list[tuple[str, str, str]]:
        return await refresh.outdated_by_source(self.c)

    # ---- очередь, вопросы ----
    async def enqueue(self, kind: str, payload: dict[str, Any], key: str, priority: int = 100) -> bool:
        if kind == "collect" and await collection_active(self.c, payload):
            return False
        stmt = insert(t.jobs).values(
            kind=kind, payload=payload, idempotency_key=key, priority=priority, max_attempts=self.max_attempts
        )
        res = await self.c.execute(stmt.on_conflict_do_nothing(index_elements=["idempotency_key"]))
        return res.rowcount == 1

    async def has_open_question(self, hotel_id: str, code: str, unit_id: str | None) -> bool:
        q = t.hotelier_questions
        cond = [q.c.hotel_id == _u(hotel_id), q.c.feature_code == code, q.c.status.in_(["open", "parsing"])]
        cond.append(q.c.unit_id.is_(None) if unit_id is None else q.c.unit_id == _u(unit_id))
        return (await self.c.execute(select(q.c.id).where(*cond).limit(1))).first() is not None

    async def close_conflict_questions(self, unit_id: str, code: str) -> int:
        """Конфликт ушёл (пересвёртка, новое наблюдение) — открытый вопрос «источники расходятся» больше не нужен."""
        q = t.hotelier_questions
        cond = [q.c.unit_id == _u(unit_id), q.c.feature_code == code, q.c.reason == "conflict", q.c.status == "open"]
        return (await self.c.execute(update(q).where(*cond).values(status="closed"))).rowcount or 0

    async def insert_question(self, row: dict[str, Any]) -> str:
        vals = {**row, "hotel_id": _u(row["hotel_id"]), "unit_id": _u(row["unit_id"]) if row.get("unit_id") else None}
        return str(
            (
                await self.c.execute(insert(t.hotelier_questions).values(**vals).returning(t.hotelier_questions.c.id))
            ).scalar()
        )

    async def get_question(self, question_id: str, *, lock: bool = False) -> dict[str, Any] | None:
        q = t.hotelier_questions
        stmt = select(q).where(q.c.id == _u(question_id))
        r = (await self.c.execute(stmt.with_for_update() if lock else stmt)).first()
        if r is None:
            return None
        d = dict(r._mapping)
        return {k: (str(v) if isinstance(v, uuid.UUID) else v) for k, v in d.items()}

    async def update_question(self, question_id: str, **fields: Any) -> None:
        q = t.hotelier_questions
        await self.c.execute(update(q).where(q.c.id == _u(question_id)).values(**fields))

    async def hotel_name(self, hotel_id: str) -> str | None:
        return (await self.c.execute(select(t.hotels.c.name).where(t.hotels.c.id == _u(hotel_id)))).scalar()


def make_uow(engine: AsyncEngine, max_attempts: int = 5) -> UnitOfWork:
    @asynccontextmanager
    async def uow() -> AsyncIterator[Repo]:
        async with engine.begin() as conn:  # исключение внутри → откат всей транзакции
            yield PgRepo(conn, max_attempts)

    return uow
