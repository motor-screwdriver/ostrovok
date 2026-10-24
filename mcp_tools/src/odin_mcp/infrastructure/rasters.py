"""Растры для view-mcp: DATA_DIR/demo/rasters/dsm.tif (+ sea_mask.tif).

Формат (ждём от data_pipeline): GeoTIFF в EPSG:25831, float32, высота поверхности (рельеф + здания) в метрах
над уровнем моря, nodata → дыра; sea_mask.tif — та же сетка, uint8, 1 = море. Если sea_mask.tif нет, морем считаются
пиксели DSM с высотой ≤ 0.3 м (так выглядит море в Copernicus DEM).
Читаем окно вокруг точки (радиус луча + запас), последние окна держим в памяти.
"""

from collections import OrderedDict
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import rasterio
from numpy.typing import NDArray
from rasterio.windows import Window, from_bounds

from odin_mcp.domain.model import ToolFailure
from odin_mcp.domain.viewshed import Surface

WINDOW_M = 5300.0
SEA_FALLBACK_M = 0.3
CACHE_WINDOWS = 2


class FileRasters:
    def __init__(self, directory: Path) -> None:
        self.dsm_path, self.sea_path = directory / "dsm.tif", directory / "sea_mask.tif"
        self._cache: OrderedDict[tuple[int, int], Surface] = OrderedDict()

    def available(self) -> bool:
        return self.dsm_path.exists()

    def version(self) -> str:
        if not self.dsm_path.exists():
            return "unavailable"
        return "dsm.tif@" + datetime.fromtimestamp(self.dsm_path.stat().st_mtime, UTC).date().isoformat()

    def surface_at(self, x: float, y: float) -> Surface:
        if not self.available():
            raise ToolFailure("source_unavailable", f"нет растра высот {self.dsm_path}")
        key = (round(x / 500), round(y / 500))  # соседние точки (фасады одного отеля) делят окно
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        surface = self._read(x, y)
        self._cache[key] = surface
        while len(self._cache) > CACHE_WINDOWS:
            self._cache.popitem(last=False)
        return surface

    def _read(self, x: float, y: float) -> Surface:
        try:
            with rasterio.open(self.dsm_path) as src:
                win = from_bounds(x - WINDOW_M, y - WINDOW_M, x + WINDOW_M, y + WINDOW_M, src.transform)
                win = win.round_offsets().round_lengths().intersection(Window(0, 0, src.width, src.height))
                heights = src.read(1, window=win, masked=True).astype(np.float32).filled(np.nan)
                t = src.window_transform(win)
                sea = self._sea(win) if self.sea_path.exists() else heights <= SEA_FALLBACK_M
        except (rasterio.errors.RasterioError, ValueError) as exc:
            raise ToolFailure(
                "out_of_region", f"точка вне растра высот или файл повреждён ({type(exc).__name__})"
            ) from exc
        return Surface(heights=heights, x0=float(t.c), y0=float(t.f), res=float(t.a), sea=np.asarray(sea, dtype=bool))

    def _sea(self, win: Window) -> NDArray[np.bool_]:
        with rasterio.open(self.sea_path) as src:
            return np.asarray(src.read(1, window=win) > 0, dtype=np.bool_)
