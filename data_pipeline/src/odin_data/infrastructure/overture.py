"""Overture Maps Places по bbox: DuckDB читает GeoParquet из публичного S3 без ключа."""

from pathlib import Path
from typing import Any

import duckdb
import structlog

log = structlog.get_logger()
BUCKET = "s3://overturemaps-us-west-2/release/{release}/theme=places/type=place/*"


def download_places(release: str, bbox: tuple[float, float, float, float], dest: Path) -> Path:
    """Выгружает места bbox в локальный parquet (кэш). Повторный вызов — no-op."""
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = bbox
    con = duckdb.connect()
    con.sql("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2';")
    log.info("overture_download", release=release)
    con.sql(
        f"""COPY (
          SELECT id, names.primary AS name, basic_category AS category, taxonomy.primary AS taxonomy,
                 websites[1] AS website, confidence, addresses[1].freeform AS address,
                 ST_X(geometry) AS lon, ST_Y(geometry) AS lat
          FROM read_parquet('{BUCKET.format(release=release)}', hive_partitioning=1)
          WHERE bbox.xmin >= {x0} AND bbox.xmax <= {x1} AND bbox.ymin >= {y0} AND bbox.ymax <= {y1}
        ) TO '{dest}' (FORMAT parquet)"""
    )
    return dest


def read_places(path: Path) -> list[dict[str, Any]]:
    con = duckdb.connect()
    cur = con.execute(f"SELECT * FROM read_parquet('{path}')")
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row, strict=True)) for row in cur.fetchall()]
