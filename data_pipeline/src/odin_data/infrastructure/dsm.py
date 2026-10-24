"""DSM 2 м (EPSG:25831): рельеф Copernicus GLO-30 + «прожиг» зданий Catastro; маска моря на той же сетке."""

from pathlib import Path

import numpy as np
import rasterio
import shapely
from pyogrio.raw import read
from rasterio import features
from rasterio.shutil import copy as rio_copy
from rasterio.transform import Affine, from_origin
from rasterio.warp import Resampling, reproject

from odin_data.infrastructure.catastro import NAME

RES = 2.0
FLOOR_M = 3.2
DEFAULT_FLOORS = 4  # части без этажей в Catastro (0) — дворы/навесы, их не прожигаем
DEM_URL = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N41_00_E002_00_DEM/Copernicus_DSM_COG_10_N41_00_E002_00_DEM.tif"


def grid(bounds_utm: tuple[float, float, float, float]) -> tuple[Affine, int, int]:
    x0, y0, x1, y1 = bounds_utm
    x0, y1 = np.floor(x0 / RES) * RES, np.ceil(y1 / RES) * RES
    w, h = int(np.ceil((x1 - x0) / RES)), int(np.ceil((y1 - y0) / RES))
    return from_origin(x0, y1, RES, RES), w, h


def terrain(dem_path: Path, transform: Affine, w: int, h: int) -> np.ndarray:
    out = np.zeros((h, w), dtype=np.float32)
    with rasterio.open(dem_path) as src:
        reproject(rasterio.band(src, 1), out, dst_transform=transform, dst_crs="EPSG:25831",
                  resampling=Resampling.bilinear)  # fmt: skip
    return out


def part_heights(folder: Path, bbox: tuple[float, float, float, float]) -> list[tuple[shapely.Geometry, float]]:
    """(контур части здания, высота над землёй в метрах). Части без этажей пропускаются."""
    meta, _, geoms, data = read(str(folder / f"{NAME}.buildingpart.gml"), bbox=bbox)
    floors = dict(zip(meta["fields"], data, strict=True))["numberOfFloorsAboveGround"]
    out = []
    for w, n in zip(geoms, floors, strict=True):
        if n is not None and int(n) > 0:
            out.append((shapely.from_wkb(w), int(n) * FLOOR_M))
    return out


def burn(base: np.ndarray, parts: list[tuple[shapely.Geometry, float]], transform: Affine) -> np.ndarray:
    """Крыша = рельеф под центроидом + высота; более высокие части перекрывают низкие."""
    inv = ~transform
    shapes = []
    for geom, height in sorted(parts, key=lambda p: p[1]):
        c = geom.centroid
        col, row = inv @ (c.x, c.y)
        r, cc = int(row), int(col)
        if 0 <= r < base.shape[0] and 0 <= cc < base.shape[1]:
            shapes.append((geom, float(base[r, cc]) + height))
    roof = features.rasterize(shapes, out_shape=base.shape, transform=transform, fill=-1.0, dtype="float32")
    return np.where(roof > 0, roof, base).astype(np.float32)


def write_cog(arr: np.ndarray, transform: Affine, dest: Path, dtype: str, nodata: float | None, **opts: str) -> None:
    tmp = dest.with_suffix(".tmp.tif")
    prof = {"driver": "GTiff", "height": arr.shape[0], "width": arr.shape[1], "count": 1, "dtype": dtype,
            "crs": "EPSG:25831", "transform": transform, "nodata": nodata}  # fmt: skip
    with rasterio.open(tmp, "w", **prof) as dst:
        dst.write(arr, 1)
    rio_copy(tmp, dest, driver="COG", compress="DEFLATE", blocksize="512", overview_resampling="nearest", **opts)
    tmp.unlink()


def sea_mask(sea_geom: shapely.Geometry, transform: Affine, shape: tuple[int, int]) -> np.ndarray:
    mask: np.ndarray = features.rasterize([(sea_geom, 1)], out_shape=shape, transform=transform, fill=0, dtype="uint8")
    return mask
