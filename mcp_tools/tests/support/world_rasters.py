"""Синтетические dsm.tif / sea_mask.tif: земля 0 м, дом 44.8 м, стены 30 м в 100 м к востоку и в 50 м к западу."""

from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin

RES, X_MIN, Y_MAX, SIZE = 10.0, 425000.0, 4587000.0, 1200


def _col(x: float) -> int:
    return int((x - X_MIN) / RES)


def _row(y: float) -> int:
    return int((Y_MAX - y) / RES)


def write_rasters(directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    dsm = np.zeros((SIZE, SIZE), dtype=np.float32)
    dsm[_row(4581100) : _row(4580900), _col(430980) : _col(431000)] = 44.8  # дом
    dsm[:, _col(431100) : _col(431110)] = 30.0  # стена к востоку
    dsm[:, _col(430920) : _col(430930)] = 30.0  # стена к западу
    sea = np.zeros((SIZE, SIZE), dtype=np.uint8)
    sea[:, _col(431500) :] = 1
    profile = {
        "driver": "GTiff",
        "height": SIZE,
        "width": SIZE,
        "count": 1,
        "crs": "EPSG:25831",
        "transform": from_origin(X_MIN, Y_MAX, RES, RES),
    }
    with rasterio.open(directory / "dsm.tif", "w", dtype="float32", nodata=-9999.0, **profile) as dst:
        dst.write(dsm, 1)
    with rasterio.open(directory / "sea_mask.tif", "w", dtype="uint8", **profile) as dst:
        dst.write(sea, 1)
    return directory
