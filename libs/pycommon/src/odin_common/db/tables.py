"""Схема БД — источник правды для всех модулей. Миграции Alembic живут в backend/migrations.

Все геометрии в EPSG:25831 (метры). Значения признаков — JSONB-скаляр + JSONB details.
"""

from geoalchemy2 import Geometry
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
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID

from odin_common.db.base import SRID, _ts, _uuid_pk, metadata

# ---------- предметная область ----------

hotels = Table(
    "hotels",
    metadata,
    _uuid_pk(),
    Column("name", Text, nullable=False),
    Column("lat", Float, nullable=False),
    Column("lon", Float, nullable=False),
    Column("geom", Geometry("POINT", srid=SRID), nullable=False),
    Column("region", Text, nullable=False, server_default="barcelona"),
    Column("osm_id", Text),
    Column("address", Text),
    Column("website", Text),
    Column("description", Text),
    Column("district_code", Text),
    Column("building_ref", Text),  # ссылка на buildings.ref (Catastro или osm)
    _ts("created_at"),
)

hotel_source_links = Table(
    "hotel_source_links",
    metadata,
    Column("hotel_id", UUID(as_uuid=True), ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False),
    Column("source", Text, nullable=False),  # osm | overture | tourism_registry
    Column("source_id", Text, nullable=False),
    Column("name", Text),
    Column("distance_m", Float),
    Column("match_score", Float),
    Column("raw", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    PrimaryKeyConstraint("source", "source_id"),
)

units = Table(
    "units",
    metadata,
    _uuid_pk(),
    Column("hotel_id", UUID(as_uuid=True), ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False),
    Column("level", Text, nullable=False),
    Column("facade_side", Text),  # N, NE, E, SE, S, SW, W, NW
    Column("azimuth_deg", Float),  # азимут внешней нормали фасада, 0 = север, по часовой
    Column("floor_from", Integer),
    Column("floor_to", Integer),
    Column("label", Text, nullable=False),  # «западный фасад», «номер 501»
    Column("geom", Geometry("GEOMETRY", srid=SRID)),  # точка-середина фасада или точка отеля
    CheckConstraint("level IN ('hotel','facade','floor_band','room')", name="units_level_chk"),
    Index("ix_units_hotel", "hotel_id"),
    # один номер — один юнит, даже при гонке двух ответов отельера (add_room_units: ON CONFLICT DO NOTHING)
    Index("uq_units_room_label", "hotel_id", "label", unique=True, postgresql_where=text("level = 'room'")),
)

features = Table(
    "features",
    metadata,
    Column("code", Text, primary_key=True),
    Column("spec", JSONB, nullable=False),  # FeatureSpec целиком (contracts/schemas/FeatureSpec.json)
    Column("version", Integer, nullable=False, server_default="1"),
    Column("status", Text, nullable=False, server_default="stable"),
    Column("created_by", Text, nullable=False, server_default="seed"),
    Column("plan", JSONB),  # закэшированный план сбора для текущей версии
    Column("plan_version", Integer),
    _ts("created_at"),
    _ts("updated_at"),
)

observations = Table(
    "observations",
    metadata,
    _uuid_pk(),
    Column("unit_id", UUID(as_uuid=True), ForeignKey("units.id", ondelete="CASCADE"), nullable=False),
    Column("feature_code", Text, ForeignKey("features.code", ondelete="CASCADE"), nullable=False),
    Column("value", JSONB),  # скаляр или null (= источник ничего не знает)
    Column("details", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    Column("source", Text, nullable=False),
    Column("source_version", Text, nullable=False),
    Column("method", Text, nullable=False),
    Column("confidence", Float, nullable=False),
    Column("evidence", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    Column("observed_at", DateTime(timezone=True), nullable=False),
    Column("job_id", BigInteger),
    Column("idempotency_key", Text, nullable=False, unique=True),
    _ts("created_at"),
    CheckConstraint("confidence >= 0 AND confidence <= 1", name="obs_conf_chk"),
    CheckConstraint(
        "method IN ('geo_compute','official_dataset','osm_tag','text_extract','hotelier','composite')",
        name="obs_method_chk",
    ),
    Index("ix_obs_unit_feature", "unit_id", "feature_code"),
)

feature_values = Table(
    "feature_values",
    metadata,
    Column("unit_id", UUID(as_uuid=True), ForeignKey("units.id", ondelete="CASCADE"), nullable=False),
    Column("feature_code", Text, ForeignKey("features.code", ondelete="CASCADE"), nullable=False),
    Column("value", JSONB),
    Column("details", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    Column("confidence", Float, nullable=False, server_default="0"),
    Column("status", Text, nullable=False),
    Column("has_conflict", Boolean, nullable=False, server_default="false"),
    Column("conflict", JSONB),  # {"values": [{value, source, method, confidence, observation_id}]}
    Column("observation_ids", ARRAY(UUID(as_uuid=True)), nullable=False, server_default="{}"),
    Column("next_check_at", DateTime(timezone=True)),
    Column("version", Integer, nullable=False, server_default="1"),
    _ts("updated_at"),
    PrimaryKeyConstraint("unit_id", "feature_code"),
    CheckConstraint("status IN ('known','unknown','conflict','stale')", name="fv_status_chk"),
    Index("ix_fv_feature", "feature_code"),
    Index("ix_fv_next_check", "next_check_at"),
)

feature_value_history = Table(
    "feature_value_history",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("unit_id", UUID(as_uuid=True), nullable=False),
    Column("feature_code", Text, nullable=False),
    Column("value", JSONB),
    Column("details", JSONB),
    Column("confidence", Float, nullable=False),
    Column("status", Text, nullable=False),
    _ts("changed_at"),
    Index("ix_fvh_unit_feature", "unit_id", "feature_code"),
)

hotelier_questions = Table(
    "hotelier_questions",
    metadata,
    _uuid_pk(),
    Column("hotel_id", UUID(as_uuid=True), ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False),
    Column("feature_code", Text, ForeignKey("features.code", ondelete="CASCADE"), nullable=False),
    Column("unit_id", UUID(as_uuid=True), ForeignKey("units.id", ondelete="SET NULL")),
    Column("reason", Text, nullable=False),  # missing | low_confidence | conflict | manual
    Column("question", Text, nullable=False),
    Column("context", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    Column("status", Text, nullable=False, server_default="open"),  # open | parsing | answered | closed
    Column("answer_text", Text),
    Column("parsed", JSONB),  # {"fields": {...}, "value": ..., "details": {...}, "understood": bool}
    Column("answered_by", Text),  # hotelier | simulator
    _ts("created_at"),
    _ts("answered_at", nullable=True),
    CheckConstraint("status IN ('open','parsing','answered','closed')", name="hq_status_chk"),
    Index("ix_hq_hotel_status", "hotel_id", "status"),
)

hotel_ask_log = Table(
    "hotel_ask_log",
    metadata,
    _uuid_pk(),
    Column("hotel_id", UUID(as_uuid=True), ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False),
    Column("question", Text, nullable=False),  # вопрос гостя, на который не нашлось фактов
    _ts("created_at"),
    Index("ix_hal_hotel_created", "hotel_id", "created_at"),
)

hotel_media = Table(
    "hotel_media",
    metadata,
    _uuid_pk(),
    Column("hotel_id", UUID(as_uuid=True), ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False),
    Column("url", Text, nullable=False),
    Column("thumb_url", Text),
    Column("source", Text, nullable=False),
    Column("license", Text),
    Column("author", Text),
    Column("title", Text),
    UniqueConstraint("hotel_id", "url", name="uq_media_hotel_url"),
)


from odin_common.db import geo_tables as _geo_tables  # noqa: E402, F401  регистрирует таблицы в metadata
from odin_common.db import service_tables as _service_tables  # noqa: E402, F401
from odin_common.db.geo_tables import *  # noqa: E402, F403
from odin_common.db.service_tables import *  # noqa: E402, F403
