"""Этап шума: noise_facades вокруг отелей (радиус NOISE_BUFFER_M)."""

import structlog

from odin_data.bootstrap import Settings
from odin_data.infrastructure import db, noise

log = structlog.get_logger()
NOISE_BUFFER_M = 120.0  # ponytail: шум нужен у фасадов отеля; дальше растёт объём дампа без пользы


def noise_facades(s: Settings) -> None:
    path = s.cache_dir / "noise" / "facanes.gpkg"
    if not path.exists():
        raise SystemExit(f"нет {path}: скачайте карту шума фасадов (Open Data BCN, mapa-estrategic-soroll)")
    with db.connect(s.database_url) as conn:
        mask = db.hotel_buffers_wkb(conn, NOISE_BUFFER_M)
        if mask is None:
            raise SystemExit("нет отелей: сначала этап hotels")
        cols = ("layer", "period", "db_value", "db_range", "geom")
        n = db.replace_rows(conn, "noise_facades", cols, noise.iter_rows(path, mask))
        db.set_source_version(conn, "bcn_noise_facades", "2017", {"rows": n, "buffer_m": NOISE_BUFFER_M})
        conn.commit()
    log.info("noise_loaded", rows=n)
