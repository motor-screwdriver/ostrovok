"""Этап DSM + маска моря -> data/demo/rasters/{dsm,sea_mask}.tif."""

import numpy as np
import shapely
import structlog

from odin_data.bootstrap import Settings
from odin_data.infrastructure import catastro, db, dsm
from odin_data.infrastructure import hgt as hgt_tile
from odin_data.infrastructure.geo import to_utm
from odin_data.infrastructure.http import download

log = structlog.get_logger()


def rasters(s: Settings) -> None:
    dem = download(dsm.DEM_URL, s.cache_dir / "dem" / "cop30_N41_E002.tif")
    folder = catastro.unpack(
        download(catastro.URL, s.cache_dir / "catastro" / f"{catastro.NAME}.zip"), s.cache_dir / "catastro" / "x"
    )
    x0, y0, x1, y1 = to_utm(shapely.box(*s.bbox)).bounds
    transform, w, h = dsm.grid((x0, y0, x1, y1))
    log.info("dsm_grid", width=w, height=h)
    base = dsm.terrain(dem, transform, w, h)
    with db.connect(s.database_url) as conn:
        row = conn.execute("SELECT ST_AsBinary(geom) FROM osm_features WHERE kind = 'sea' LIMIT 1").fetchone()
    sea = shapely.from_wkb(row[0]) if row else None
    mask = dsm.sea_mask(sea, transform, (h, w)) if sea is not None else np.zeros((h, w), dtype="uint8")
    base[mask == 1] = 0.0  # DEM над морем содержит шум волн/судов
    parts = dsm.part_heights(folder, (x0, y0, x1, y1))
    log.info("dsm_parts", parts=len(parts))
    out = np.round(dsm.burn(base, parts, transform), 1)
    out_dir = s.demo_dir / "rasters"
    out_dir.mkdir(parents=True, exist_ok=True)
    dsm.write_cog(out, transform, out_dir / "dsm.tif", "float32", -9999.0, predictor="3", level="9")
    dsm.write_cog(mask, transform, out_dir / "sea_mask.tif", "uint8", None, predictor="2", level="9")
    with db.connect(s.database_url) as conn:
        db.set_source_version(conn, "copernicus_dem_glo30", "2021_1", {"res_m": dsm.RES, "parts": len(parts)})
        conn.commit()
    log.info("rasters_written", mb=round(sum(p.stat().st_size for p in out_dir.glob("*.tif")) / 1e6, 1))


def hgt(s: Settings) -> None:
    """Высоты 30 м для GraphHopper (провайдер skadi): data/demo/graphhopper/skadi/N41E002.hgt.gz."""
    dem = download(dsm.DEM_URL, s.cache_dir / "dem" / "cop30_N41_E002.tif")
    dest = hgt_tile.write_gz(dem, 41, 2, s.demo_dir / "graphhopper" / "skadi")
    log.info("hgt_done", dest=str(dest), mb=round(dest.stat().st_size / 1e6, 1))
