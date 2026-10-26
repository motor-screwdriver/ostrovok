"""Кабинет отельера: вопросы, ответы, факты. Задачи агентам — через очередь jobs."""

import hashlib
import json
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from odin_common.db.service_tables import search_log
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import features, hotel_ask_log, hotelier_questions, hotels, units
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from odin_api.infrastructure.common import enqueue, iso, listed, sid
from odin_api.infrastructure.hotel_repo import summary_select, summary_view

Json = dict[str, Any]
q = hotelier_questions


class HotelierRepo:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def hotels(self) -> list[Json]:
        open_q = select(func.count()).where(q.c.hotel_id == hotels.c.id, q.c.status == "open").scalar_subquery()
        conflicts = (
            select(func.count())
            .select_from(fv.join(units, units.c.id == fv.c.unit_id))
            .where(units.c.hotel_id == hotels.c.id, fv.c.has_conflict)
            .scalar_subquery()
        )
        stmt = summary_select().add_columns(open_q.label("open_questions"), conflicts.label("conflicts"))
        async with self.engine.connect() as conn:
            rows = (await conn.execute(stmt.where(listed()).order_by(hotels.c.name, hotels.c.id))).all()
        return [{"hotel": summary_view(r), "open_questions": r.open_questions, "conflicts": r.conflicts} for r in rows]

    async def hotel_exists(self, hotel_id: str) -> bool:
        async with self.engine.connect() as conn:
            return (await conn.execute(select(hotels.c.id).where(hotels.c.id == UUID(hotel_id)))).first() is not None

    async def questions(self, hotel_id: str, status: str | None) -> list[Json]:
        stmt = _question_select().where(q.c.hotel_id == UUID(hotel_id)).order_by(q.c.created_at.desc(), q.c.id)
        if status:
            stmt = stmt.where(q.c.status == status)
        async with self.engine.connect() as conn:
            return [_question(r) for r in (await conn.execute(stmt)).all()]

    async def question(self, question_id: str) -> Json | None:
        async with self.engine.connect() as conn:
            return await _get_question(conn, question_id)

    async def answer(self, question_id: str, text: str, now: datetime) -> Json | str:
        """Json — обновлённый вопрос; "missing" — нет такого; иначе текущий статус, мешающий ответить."""
        async with self.engine.begin() as conn:
            row = (await conn.execute(select(q.c.status).where(q.c.id == UUID(question_id)).with_for_update())).first()
            if row is None:
                return "missing"
            if row.status != "open":
                return str(row.status)
            await conn.execute(
                q.update()
                .where(q.c.id == UUID(question_id))
                .values(status="parsing", answer_text=text, answered_by="hotelier", answered_at=now)
            )
            # ключ уникален на попытку (время ответа): повторённый дословно непонятый ответ ставит новую задачу
            key = f"answer:{question_id}:{hashlib.sha1(text.encode()).hexdigest()}:{now.isoformat()}"
            await enqueue(conn, "hotelier_answer", {"question_id": question_id}, key, 10)
            return await _get_question(conn, question_id) or "missing"

    async def fact_row(self, hotel_id: str, code: str, unit_id: str | None) -> Json | str | None:
        stmt = (
            select(fv.c.unit_id, fv.c.version, units.c.level)
            .join(units, units.c.id == fv.c.unit_id)
            .where(units.c.hotel_id == UUID(hotel_id), fv.c.feature_code == code)
        )
        if unit_id:
            stmt = stmt.where(fv.c.unit_id == UUID(unit_id))
        async with self.engine.connect() as conn:
            rows = (await conn.execute(stmt)).all()
        if len(rows) > 1:
            rows = [r for r in rows if r.level == "hotel"] if unit_id is None else rows
            if len(rows) != 1:
                return "ambiguous"
        return {"unit_id": str(rows[0].unit_id), "version": rows[0].version} if rows else None

    async def searched_queries(self, hotel_id: str, days: int, limit: int) -> list[Json]:
        """Поиски за окно, где отель был в выдаче: hotel_ids лежит в parsed._context."""
        stmt = (
            select(search_log.c.query, search_log.c.parsed, search_log.c.created_at)
            .where(
                search_log.c.parsed["_context"]["hotel_ids"].op("@>")(func.to_jsonb(hotel_id)),
                search_log.c.created_at > func.now() - timedelta(days=days),
            )
            .order_by(search_log.c.created_at.desc())
            .limit(limit)
        )
        async with self.engine.connect() as conn:
            return [
                {"query": r.query, "parsed": r.parsed, "created_at": iso(r.created_at)}
                for r in (await conn.execute(stmt)).all()
            ]

    async def log_chat_question(self, hotel_id: str, question: str) -> None:
        stmt = insert(hotel_ask_log).values(hotel_id=hotel_id, question=question)
        async with self.engine.begin() as conn:
            await conn.execute(stmt)

    async def chat_questions(self, hotel_id: str, days: int, limit: int) -> list[Json]:
        stmt = (
            select(hotel_ask_log.c.question, hotel_ask_log.c.created_at)
            .where(
                hotel_ask_log.c.hotel_id == hotel_id,
                hotel_ask_log.c.created_at > func.now() - timedelta(days=days),
            )
            .order_by(hotel_ask_log.c.created_at.desc())
            .limit(limit)
        )
        async with self.engine.connect() as conn:
            return [{"question": r.question, "created_at": iso(r.created_at)} for r in (await conn.execute(stmt)).all()]

    async def enqueue_review(self, payload: Json) -> int:
        key = _review_key(payload)
        async with self.engine.begin() as conn:
            return await enqueue(conn, "fact_review", payload, key, 10)


def _review_key(p: Json) -> str:
    """Версия + действие + хэш значения: «подтвердить», затем «исправить» — разные задачи, повтор того же — одна."""
    content = json.dumps([p.get("value"), (p.get("text") or "").strip()], sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha1(content.encode()).hexdigest()[:16]
    return f"review:{p['hotel_id']}:{p['feature_code']}:{p['unit_id']}:{p['expected_version']}:{p['action']}:{digest}"


def _question_select() -> Any:
    title = select(features.c.spec["title_ru"].astext).where(features.c.code == q.c.feature_code).scalar_subquery()
    unit = select(units.c.label).where(units.c.id == q.c.unit_id).scalar_subquery()
    return select(q, title.label("feature_title"), unit.label("unit_label"))


async def _get_question(conn: AsyncConnection, question_id: str) -> Json | None:
    row = (await conn.execute(_question_select().where(q.c.id == UUID(question_id)))).first()
    return None if row is None else _question(row)


def _question(r: Any) -> Json:
    return {
        "id": str(r.id),
        "hotel_id": str(r.hotel_id),
        "feature_code": r.feature_code,
        "feature_title": r.feature_title,
        "unit_id": sid(r.unit_id),
        "unit_label": r.unit_label,
        "reason": r.reason,
        "question": r.question,
        "context": r.context or {},
        "status": r.status,
        "answer_text": r.answer_text,
        "parsed": r.parsed,
        "answered_by": r.answered_by,
        "created_at": iso(r.created_at),
        "answered_at": iso(r.answered_at),
    }
