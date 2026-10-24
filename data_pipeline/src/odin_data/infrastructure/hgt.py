"""Copernicus GLO-30 -> SRTMGL1 .hgt (3601x3601, int16 big-endian) для провайдера высот GraphHopper skadi."""

import gzip
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

SIZE = 3601
STEP = 1 / 3600
VOID = -32768


def tile_name(lat: int, lon: int) -> str:
    return f"{'N' if lat >= 0 else 'S'}{abs(lat):02d}{'E' if lon >= 0 else 'W'}{abs(lon):03d}"


def to_hgt(src: Path, lat: int, lon: int) -> np.ndarray:
    """Сетка узлов (углы тайла включены): пиксели Copernicus — площадные, билинейно переносим в узлы."""
    out = np.full((SIZE, SIZE), np.nan, dtype="float32")
    dst = from_origin(lon - STEP / 2, lat + 1 + STEP / 2, STEP, STEP)
    with rasterio.open(src) as r:
        reproject(rasterio.band(r, 1), out, dst_transform=dst, dst_crs="EPSG:4326", resampling=Resampling.bilinear,
                  dst_nodata=np.nan)  # fmt: skip
    return np.where(np.isnan(out), VOID, np.rint(out)).astype(">i2")


def write_gz(src: Path, lat: int, lon: int, out_dir: Path) -> Path:
    """Раскладка GraphHopper skadi: плоский каталог, <dir>/N41E002.hgt.gz."""
    name = tile_name(lat, lon)
    dest = out_dir / f"{name}.hgt.gz"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wb", compresslevel=9) as fh:
        fh.write(to_hgt(src, lat, lon).tobytes())
    return dest
