"""Gauge-метрики из БД: состояние данных, собранных пайплайном.

Счётчики mcp-tools/worker растут только при живой работе; на демо-данных, собранных заранее,
дашборды читают эти срезы. Обновляются фоновой задачей API (см. interface.app).
"""

from collections.abc import Sequence
from typing import Any

from prometheus_client import Gauge
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

OBSERVATIONS = Gauge("odin_db_observations", "Наблюдения в БД по источникам", ["source"])
SOURCE_AGE = Gauge("odin_db_source_age_seconds", "Возраст последней загрузки источника", ["source"])
SOURCE_VERSION = Gauge("odin_db_source_version_info", "Версия источника (значение всегда 1)", ["source", "version"])
CACHE_ENTRIES = Gauge("odin_db_cache_entries", "Записи кэша источников", ["source", "state"])  # fresh | expired
OPEN_CONFLICTS = Gauge("odin_db_open_conflicts", "Открытые конфликты значений признаков", ["feature_code"])
QUESTIONS = Gauge("odin_db_hotelier_questions", "Вопросы отельеру", ["status", "reason"])
JOBS = Gauge("odin_db_jobs", "Задачи очереди по видам и статусам", ["kind", "status"])
JOBS_FAILED = Gauge("odin_db_jobs_failed", "Задачи с ошибкой или в dead", ["kind", "status"])

Row = Sequence[Any]


def _set_all(gauge: Gauge, rows: Sequence[Row]) -> None:
    """Подменяет все серии gauge: исчезнувшие в БД значения не должны висеть старыми."""
    gauge.clear()
    for *labels, value in rows:
        gauge.labels(*labels).set(float(value))


async def _rows(conn: AsyncConnection, sql: str) -> list[Row]:
    return [tuple(r) for r in (await conn.execute(text(sql))).all()]


async def refresh_db_metrics(engine: AsyncEngine) -> None:
    """Один проход: несколько лёгких агрегатов в одном соединении."""
    async with engine.connect() as conn:
        _set_all(OBSERVATIONS, await _rows(conn, "SELECT source, count(*) FROM observations GROUP BY 1"))
        _set_all(
            SOURCE_AGE, await _rows(conn, "SELECT source, extract(epoch FROM now() - updated_at) FROM source_versions")
        )
        _set_all(SOURCE_VERSION, await _rows(conn, "SELECT source, version, 1 FROM source_versions"))
        _set_all(CACHE_ENTRIES, await _rows(conn, """
            SELECT source, CASE WHEN expires_at < now() THEN 'expired' ELSE 'fresh' END, count(*)
            FROM source_cache GROUP BY 1, 2"""))  # fmt: skip
        _set_all(OPEN_CONFLICTS, await _rows(conn, """
            SELECT feature_code, count(*) FROM feature_values WHERE has_conflict GROUP BY 1"""))  # fmt: skip
        _set_all(QUESTIONS, await _rows(conn, "SELECT status, reason, count(*) FROM hotelier_questions GROUP BY 1, 2"))
        jobs = await _rows(conn, "SELECT kind, status, count(*) FROM jobs GROUP BY 1, 2")
    _set_all(JOBS, jobs)
    _set_all(JOBS_FAILED, [r for r in jobs if r[1] in ("failed", "dead")])
