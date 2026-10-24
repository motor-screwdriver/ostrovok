"""Футпринт собственного здания: какие точки луча лежат внутри него (там DSM — это крыша/стены самого отеля)."""

from itertools import pairwise

import numpy as np
from numpy.typing import NDArray

Ring = list[tuple[float, float]]


def inside_rings(xs: NDArray[np.float64], ys: NDArray[np.float64], rings: list[Ring]) -> NDArray[np.bool_]:
    """Чётно-нечётное правило по всем кольцам (внешние и дыры всех полигонов): True — точка внутри футпринта."""
    inside = np.zeros(xs.shape, dtype=np.bool_)
    for ring in rings:
        for (x1, y1), (x2, y2) in pairwise(ring):
            if y1 == y2:
                continue
            crosses = (ys < y1) != (ys < y2)
            x_at = x1 + (ys - y1) * (x2 - x1) / (y2 - y1)
            inside ^= crosses & (xs < x_at)
    return inside
