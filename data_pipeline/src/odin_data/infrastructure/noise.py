"""Карта шума по фасадам (BCN, 2017): сегмент фасада -> строки noise_facades (слой × период)."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import shapely
from pyogrio.raw import read
from shapely.prepared import prep

from odin_data.infrastructure.db import ewkb

LAYER = "2017_Facanes_Mapa_Estrategic_Soroll_BCN"
# (layer, period, поле GPKG). Нули у railway/leisure = «шума от источника нет» -> строка не пишется.
FIELDS = (
    ("total", "ld", "Total_Ld"), ("total", "le", "Total_Le"), ("total", "ln", "Total_Ln"),
    ("total", "lden", "Total_Lden"),
    ("traffic", "lden", "Transit_viari_Lden"), ("traffic", "ln", "Transit_viari_Ln"),
    ("railway", "lden", "Transit_ferroviari_Lden"), ("railway", "ln", "Transit_ferroviari_Ln"),
    ("leisure", "ln", "Oci_Ln"),
)  # fmt: skip


def db_range(value: float) -> str:
    low = int(value // 5 * 5)
    return f"{low}-{low + 5}"


def iter_rows(path: Path, mask: Any) -> Iterator[tuple[Any, ...]]:
    """(layer, period, db_value, db_range, geom_ewkb_hex) для сегментов внутри mask (EPSG:25831)."""
    meta, _, geoms, data = read(str(path), layer=LAYER, bbox=mask.bounds)
    cols = dict(zip(meta["fields"], data, strict=True))
    pm = prep(mask)
    for i, w in enumerate(geoms):
        g = shapely.from_wkb(w)
        if g.is_empty or not pm.intersects(g):
            continue
        hexg = ewkb(g)
        for layer, period, field in FIELDS:
            v = float(cols[field][i])
            if v > 0:
                yield layer, period, round(v, 1), db_range(v), hexg


def loudest_near(path: Path, x: float, y: float, radius: float) -> dict[str, float]:
    """Самый громкий фасад слоя total в radius м от точки (EPSG:25831) по периодам: датчик висит на уличной стороне,
    а ближайший по расстоянию отрезок бывает двором или торцом соседнего дома."""
    meta, _, geoms, data = read(str(path), layer=LAYER, bbox=(x - radius, y - radius, x + radius, y + radius))
    cols = dict(zip(meta["fields"], data, strict=True))
    point = shapely.Point(x, y)
    out: dict[str, float] = {}
    for i, w in enumerate(geoms):
        if shapely.from_wkb(w).distance(point) > radius:
            continue
        for layer, period, field in FIELDS:
            if layer == "total" and (v := float(cols[field][i])) > 0:
                out[period] = max(out.get(period, 0.0), round(v, 1))
    return out
