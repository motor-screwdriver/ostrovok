"""Перепроекция WGS84 <-> EPSG:25831 (shapely + pyproj)."""

from typing import Any

import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry.base import BaseGeometry

_TO_UTM = Transformer.from_crs(4326, 25831, always_xy=True)
_TO_WGS = Transformer.from_crs(25831, 4326, always_xy=True)


def _apply(transformer: Transformer, coords: Any) -> Any:
    x, y = transformer.transform(coords[:, 0], coords[:, 1])
    return np.column_stack([x, y])


def to_utm(geom: BaseGeometry) -> BaseGeometry:
    return shapely.transform(geom, lambda c: _apply(_TO_UTM, c))


def to_wgs(geom: BaseGeometry) -> BaseGeometry:
    return shapely.transform(geom, lambda c: _apply(_TO_WGS, c))


def lonlat_to_utm(lon: float, lat: float) -> tuple[float, float]:
    x, y = _TO_UTM.transform(lon, lat)
    return float(x), float(y)


def utm_to_lonlat(x: float, y: float) -> tuple[float, float]:
    lon, lat = _TO_WGS.transform(x, y)
    return float(lon), float(lat)
