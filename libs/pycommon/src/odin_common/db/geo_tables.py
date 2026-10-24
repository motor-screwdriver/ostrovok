"""Гео-слои региона (грузит data_pipeline). EPSG:25831. Общая metadata с tables.py."""

from geoalchemy2 import Geometry
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Float,
    Index,
    Integer,
    PrimaryKeyConstraint,
    Table,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB

from odin_common.db.base import SRID, metadata

osm_features = Table(
    "osm_features",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("osm_type", Text, nullable=False),  # node | way | relation
    Column("osm_id", BigInteger, nullable=False),
    Column("kind", Text, nullable=False),  # poi|road|railway|building|water|coastline|beach|park|landuse
    Column("name", Text),
    Column("tags", JSONB, nullable=False),
    Column("geom", Geometry("GEOMETRY", srid=SRID), nullable=False),
    Index("ix_osm_kind", "kind"),
    Index("ix_osm_tags", "tags", postgresql_using="gin"),
)

buildings = Table(
    "buildings",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("source", Text, nullable=False),  # catastro | osm
    Column("ref", Text, nullable=False),
    Column("floors_above", Integer),
    Column("year_built", Integer),
    Column("height_m", Float),
    Column("condition", Text),
    Column("geom", Geometry("MULTIPOLYGON", srid=SRID), nullable=False),
    UniqueConstraint("source", "ref", name="uq_buildings_source_ref"),
)

noise_facades = Table(
    "noise_facades",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("layer", Text, nullable=False),  # total | traffic | railway | leisure
    Column("period", Text, nullable=False),  # lden | ld | le | ln
    Column("db_value", Float),  # уровень, дБ(A); для диапазонов — нижняя граница
    Column("db_range", Text),  # исходная метка диапазона, напр. "65-70"
    Column("geom", Geometry("GEOMETRY", srid=SRID), nullable=False),
)

districts = Table(
    "districts",
    metadata,
    Column("code", Text, primary_key=True),  # "d:01" район, "b:001" квартал
    Column("kind", Text, nullable=False),  # district | neighbourhood
    Column("name", Text, nullable=False),
    Column("parent_code", Text),
    Column("geom", Geometry("MULTIPOLYGON", srid=SRID), nullable=False),
)

overture_places = Table(
    "overture_places",
    metadata,
    Column("id", Text, primary_key=True),
    Column("name", Text),
    Column("category", Text),
    Column("website", Text),
    Column("confidence", Float),
    Column("raw", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    Column("geom", Geometry("POINT", srid=SRID), nullable=False),
)

city_points = Table(
    "city_points",
    metadata,
    Column("dataset", Text, nullable=False),  # wifi | playground | construction | event | bicing | air_station | ...
    Column("id", Text, nullable=False),
    Column("name", Text),
    Column("props", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    Column("valid_from", DateTime(timezone=True)),
    Column("valid_to", DateTime(timezone=True)),
    Column("geom", Geometry("GEOMETRY", srid=SRID), nullable=False),
    PrimaryKeyConstraint("dataset", "id"),
)
