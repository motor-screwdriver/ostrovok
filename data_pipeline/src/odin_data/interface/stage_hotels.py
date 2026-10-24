"""Этапы районов и отелей: BCN ∪ OSM ∪ Overture ∪ реестр туризма -> hotels (+ ссылки на источники)."""

import datetime
from typing import Any

import psycopg
import shapely
import structlog
from shapely.prepared import prep

from odin_data.application.hotels import MergedHotel, merge_hotels
from odin_data.bootstrap import Settings
from odin_data.domain.hotel_quality import find_flags
from odin_data.domain.selection import Pick, select_diverse
from odin_data.infrastructure import db, hotels_db, overture
from odin_data.infrastructure.districts import load_districts
from odin_data.infrastructure.geo import lonlat_to_utm
from odin_data.infrastructure.hotel_sources import load_bcn_hotels, load_registry, overture_hotels
from odin_data.infrastructure.http import SourceUnavailable
from odin_data.infrastructure.osm import osm_hotel_candidates

log = structlog.get_logger()
COAST_M = 700.0


def districts(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        _, version = load_districts(conn, s.cache_dir)
        db.set_source_version(conn, "bcn_districts", version, {"package": "20170706-districtes-barris"})
        conn.commit()
    log.info("districts_loaded")


def _sea(conn: psycopg.Connection[Any]) -> Any:
    row = conn.execute("SELECT ST_AsBinary(geom) FROM osm_features WHERE kind='sea' LIMIT 1").fetchone()
    return prep(shapely.from_wkb(row[0]).buffer(COAST_M)) if row else None


def _district_of(conn: psycopg.Connection[Any]) -> list[tuple[str, Any]]:
    rows = conn.execute("SELECT code, ST_AsBinary(geom) FROM districts WHERE kind='district'").fetchall()
    return [(r[0], prep(shapely.from_wkb(r[1]))) for r in rows]


def hotels(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        bcn_c, bcn_ver = load_bcn_hotels(s.cache_dir)
        osm_c = osm_hotel_candidates(conn)
        pq = next(iter(sorted((s.cache_dir / "overture").glob("places_*.parquet"))), None)
        ovt_c = overture_hotels(overture.read_places(pq), lonlat_to_utm) if pq else []
        try:
            reg_c = load_registry(s.cache_dir)
        except SourceUnavailable as exc:
            log.warning("registry_unavailable", error=str(exc))
            reg_c = []
        merged = merge_hotels(bcn_c, osm_c, ovt_c, reg_c)
        chosen = _choose(conn, merged, s.hotel_limit)
        dist: dict[str, str | None] = {h.key: d for h, d in chosen}
        hotels_db.write_hotels(conn, [h for h, _ in chosen], dist)
        db.set_source_version(conn, "bcn_hotels", bcn_ver, {"records": len(bcn_c)})
        db.set_source_version(conn, "tourism_registry", _today(), {"records": len(reg_c), "dataset": "t2h3-cgys"})
        conn.commit()
    log.info("hotels_loaded", candidates=len(merged), chosen=len(chosen), registry=len(reg_c), overture=len(ovt_c))


def _today() -> str:
    return datetime.date.today().isoformat()


def _choose(conn: psycopg.Connection[Any], merged: list[MergedHotel], limit: int) -> list[tuple[MergedHotel, str]]:
    """Уже загруженные отели остаются (стабильность id и разметки); недостающее добирается разнообразно."""
    sea, dists = _sea(conn), _district_of(conn)
    have = hotels_db.existing_ids(conn)
    flags = find_flags([h.entry for h in merged])  # дубликаты и не-отели новыми в выборку не попадают
    ok: dict[str, tuple[MergedHotel, str]] = {}
    picks = []
    for h in merged:
        m = h.master
        if m.x is None or m.y is None or (h.key in flags and str(h.hotel_id) not in have):
            continue
        pt = shapely.Point(m.x, m.y)
        code = next((c for c, poly in dists if poly.contains(pt)), None)
        if code is None:
            continue
        ok[h.key] = (h, code)
        if str(h.hotel_id) not in have:
            picks.append(Pick(h.key, code, bool(sea and sea.contains(pt)), len(h.sources)))
    kept = [v for v in ok.values() if str(v[0].hotel_id) in have]
    return kept + [ok[k] for k in select_diverse(picks, limit - len(kept))]
