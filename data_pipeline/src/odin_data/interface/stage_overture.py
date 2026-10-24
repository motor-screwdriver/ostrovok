"""Этап Overture Places -> overture_places (confidence >= MIN_CONFIDENCE)."""

import re

import shapely
import structlog

from odin_data.bootstrap import Settings
from odin_data.infrastructure import db, overture
from odin_data.infrastructure.geo import lonlat_to_utm

log = structlog.get_logger()
MIN_CONFIDENCE = 0.5


def places(s: Settings) -> None:
    path = next(iter(sorted((s.cache_dir / "overture").glob("places_*.parquet"))), None)
    if path is None:
        release = "2026-10-21.0"  # ponytail: релиз зафиксирован; новый — менять здесь и в sources/overture.yaml
        path = overture.download_places(release, s.bbox, s.cache_dir / "overture" / f"places_{release}.parquet")
    rows = []
    for p in overture.read_places(path):
        if (p.get("confidence") or 0) < MIN_CONFIDENCE:
            continue
        x, y = lonlat_to_utm(p["lon"], p["lat"])
        raw = {k: p.get(k) for k in ("taxonomy", "address")}
        rows.append((p["id"], p.get("name"), p.get("category"), p.get("website"), p["confidence"], db.jdump(raw),
                     db.ewkb(shapely.Point(x, y))))  # fmt: skip
    with db.connect(s.database_url) as conn:
        n = db.replace_rows(
            conn, "overture_places", ("id", "name", "category", "website", "confidence", "raw", "geom"), rows
        )
        version = re.sub(r"^places_|\.parquet$", "", path.name)
        db.set_source_version(conn, "overture_places", version, {"rows": n})
        conn.commit()
    log.info("overture_loaded", rows=n)
