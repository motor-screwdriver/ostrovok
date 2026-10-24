"""Точка в футпринте: чётно-нечётное правило, дыры."""

import numpy as np

from odin_mcp.domain.footprint import inside_rings

SQUARE = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0), (0.0, 0.0)]
HOLE = [(4.0, 4.0), (6.0, 4.0), (6.0, 6.0), (4.0, 6.0), (4.0, 4.0)]


def test_inside_outside_and_courtyard_hole():
    xs, ys = np.array([5.0, 11.0, 5.0, -1.0]), np.array([1.0, 5.0, 5.0, 5.0])

    assert inside_rings(xs, ys, [SQUARE, HOLE]).tolist() == [True, False, False, False]


def test_no_rings_means_nothing_inside():
    assert not inside_rings(np.array([1.0]), np.array([1.0]), []).any()
