"""Служебные таблицы: очередь, кэш источников, версии источников, лог поиска, разметка."""

from geoalchemy2 import Geometry  # noqa: F401
from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    PrimaryKeyConstraint,
    Table,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from odin_common.db.base import _ts, _uuid_pk, metadata

# ---------- служебное ----------

jobs = Table(
    "jobs",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("kind", Text, nullable=False),
    Column("payload", JSONB, nullable=False),
    Column("idempotency_key", Text, nullable=False, unique=True),
    Column("status", Text, nullable=False, server_default="queued"),
    Column("attempts", Integer, nullable=False, server_default="0"),
    Column("max_attempts", Integer, nullable=False, server_default="5"),
    Column("priority", Integer, nullable=False, server_default="100"),  # меньше = раньше
    Column("run_after", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("locked_by", Text),
    Column("locked_at", DateTime(timezone=True)),
    Column("last_error", Text),
    Column("result", JSONB),
    _ts("created_at"),
    _ts("updated_at"),
    CheckConstraint("status IN ('queued','running','done','failed','dead')", name="jobs_status_chk"),
    Index("ix_jobs_pick", "status", "priority", "run_after"),
)

Index(
    "ix_jobs_active_collect",
    jobs.c.payload["unit_id"].astext,
    jobs.c.payload["feature_code"].astext,
    postgresql_where=text("kind = 'collect' AND status IN ('queued', 'running')"),
)

source_cache = Table(
    "source_cache",
    metadata,
    Column("source", Text, nullable=False),
    Column("key", Text, nullable=False),
    Column("response", JSONB, nullable=False),
    Column("source_version", Text),
    Column("fetched_at", DateTime(timezone=True), nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    PrimaryKeyConstraint("source", "key"),
)

source_versions = Table(
    "source_versions",
    metadata,
    Column("source", Text, primary_key=True),
    Column("version", Text, nullable=False),
    Column("meta", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    _ts("updated_at"),
)

search_log = Table(
    "search_log",
    metadata,
    _uuid_pk(),
    Column("query", Text, nullable=False),
    Column("parsed", JSONB, nullable=False),
    Column("unmapped", JSONB, nullable=False, server_default=text("'[]'::jsonb")),
    Column("result_count", Integer, nullable=False, server_default="0"),
    Column("latency_ms", Float),
    _ts("created_at"),
)

# Аудит каждого вызова LLM, включая replay (api, worker, mcp-tools): кто, что спросил и получил, почём.
llm_audit = Table(
    "llm_audit",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    _ts("created_at"),
    Column("service", Text),
    Column("client_ip", Text),
    Column("user_agent", Text),
    Column("route", Text),
    Column("request_id", Text),
    Column("purpose", Text, nullable=False),
    Column("provider", Text, nullable=False),
    Column("model", Text, nullable=False),
    Column("status", Text, nullable=False),  # ok, cache_hit, unavailable, deferred, refused, cancelled
    Column("error", Text),
    Column("input_tokens", Integer, nullable=False, server_default="0"),
    Column("output_tokens", Integer, nullable=False, server_default="0"),
    Column("rub", Float, nullable=False, server_default="0"),
    Column("latency_ms", Float, nullable=False),
    Column("prompt", Text),
    Column("response", Text),  # JSON ответа модели (или кассеты), первые 2000 символов
    Index("ix_llm_audit_created", "created_at"),
)

# Аудит HTTP-запросов к API (действия пользователей и жюри): IP, UA, маршрут, тело запроса, статус, задержка.
request_audit = Table(
    "request_audit",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    _ts("created_at"),
    Column("client_ip", Text),
    Column("user_agent", Text),
    Column("route", Text),  # шаблон маршрута FastAPI: /api/v1/hotels/{hotel_id}
    Column("request_id", Text),
    Column("method", Text, nullable=False),
    Column("path", Text, nullable=False),
    Column("query", Text),
    Column("body", Text),
    Column("accept_language", Text),
    Column("referer", Text),
    Column("status", Integer, nullable=False),
    Column("latency_ms", Float, nullable=False),
    Index("ix_request_audit_created", "created_at"),
)

# Геолокация IP посетителей (ip-api.com, один запрос на новый IP): страна, город, провайдер, тип сети.
client_geo = Table(
    "client_geo",
    metadata,
    Column("ip", Text, primary_key=True),
    Column("country", Text),
    Column("country_code", Text),
    Column("region", Text),
    Column("city", Text),
    Column("lat", Float),
    Column("lon", Float),
    Column("timezone", Text),
    Column("isp", Text),
    Column("org", Text),
    Column("asn", Text),
    Column("mobile", Boolean),
    Column("proxy", Boolean),  # VPN / прокси / Tor
    Column("hosting", Boolean),  # дата-центр: скрипт или сервер, а не человек
    Column("raw", JSONB),
    _ts("fetched_at"),
)

labels = Table(
    "labels",
    metadata,
    Column("hotel_id", UUID(as_uuid=True), ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False),
    Column("unit", Text, nullable=False),  # "hotel" или сторона фасада "W"
    Column("feature_code", Text, nullable=False),
    Column("true_value", JSONB),
    Column("label_source", Text, nullable=False),
    Column("needs_human_check", Boolean, nullable=False),
    PrimaryKeyConstraint("hotel_id", "unit", "feature_code"),
)
