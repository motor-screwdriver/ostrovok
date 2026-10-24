"""Запись в Postgres/PostGIS через psycopg (sync, COPY). Каждый этап — одна транзакция."""

import json
from collections.abc import Iterable, Sequence
from typing import Any

import psycopg
import shapely
from shapely.geometry.base import BaseGeometry

SRID = 25831


def connect(url: str) -> psycopg.Connection[Any]:
    return psycopg.connect(url, autocommit=False)


def ewkb(geom: BaseGeometry) -> str:
    """HEX EWKB с SRID — PostGIS принимает его текстовым вводом в COPY."""
    return str(shapely.to_wkb(shapely.set_srid(geom, SRID), hex=True, include_srid=True))


def jdump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def copy_rows(conn: psycopg.Connection[Any], table: str, columns: Sequence[str], rows: Iterable[Sequence[Any]]) -> int:
    n = 0
    cols = ", ".join(columns)
    with conn.cursor() as cur, cur.copy(f"COPY {table} ({cols}) FROM STDIN") as cp:
        for row in rows:
            cp.write_row(row)
            n += 1
    return n


def replace_rows(
    conn: psycopg.Connection[Any],
    table: str,
    columns: Sequence[str],
    rows: Iterable[Sequence[Any]],
    where: str = "TRUE",
    params: Sequence[Any] = (),
) -> int:
    """Идемпотентная перезаливка среза таблицы: DELETE по условию + COPY в одной транзакции."""
    with conn.cursor() as cur:
        cur.execute(f"DELETE FROM {table} WHERE {where}", params)
    return copy_rows(conn, table, columns, rows)


def set_source_version(
    conn: psycopg.Connection[Any], source: str, version: str, meta: dict[str, Any], *, merge: bool = False
) -> None:
    """merge=True: ключи meta дописываются к существующим (этап, который правит часть слоя, не стирает чужое)."""
    new_meta = "source_versions.meta || EXCLUDED.meta" if merge else "EXCLUDED.meta"
    conn.execute(
        f"""INSERT INTO source_versions (source, version, meta, updated_at) VALUES (%s, %s, %s, now())
           ON CONFLICT (source) DO UPDATE SET version = EXCLUDED.version, meta = {new_meta}, updated_at = now()""",
        (source, version, jdump(meta)),
    )


def hotel_buffers_wkb(conn: psycopg.Connection[Any], buffer_m: float) -> BaseGeometry | None:
    """Объединение буферов вокруг всех отелей (EPSG:25831) — маска обрезки тяжёлых слоёв."""
    row = conn.execute("SELECT ST_AsBinary(ST_Union(ST_Buffer(geom, %s))) FROM hotels", (buffer_m,)).fetchone()
    return shapely.from_wkb(row[0]) if row and row[0] else None
