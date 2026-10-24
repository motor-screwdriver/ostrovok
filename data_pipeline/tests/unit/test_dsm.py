import numpy as np
from shapely.geometry import box

from odin_data.infrastructure import dsm


def test_grid_snaps_origin_to_resolution() -> None:
    transform, w, h = dsm.grid((1001.3, 2000.0, 1011.0, 2009.1))

    assert (transform.c, transform.f) == (1000.0, 2010.0)
    assert (w, h) == (6, 5)


def test_burn_adds_building_height_to_ground_under_centroid() -> None:
    transform, w, h = dsm.grid((0, 0, 20, 20))
    ground = np.full((h, w), 10.0, dtype=np.float32)

    out = dsm.burn(ground, [(box(4, 4, 12, 12), 9.6)], transform)

    assert out[6, 4] == np.float32(19.6)  # клетка центроида здания
    assert out[0, 0] == 10.0  # вне здания рельеф не тронут


def test_burn_taller_part_wins_overlap() -> None:
    transform, w, h = dsm.grid((0, 0, 20, 20))
    ground = np.zeros((h, w), dtype=np.float32)

    out = dsm.burn(ground, [(box(2, 2, 14, 14), 25.6), (box(2, 2, 14, 14), 3.2)], transform)

    assert out[6, 4] == np.float32(25.6)


def test_burn_without_buildings_returns_terrain_copy() -> None:
    transform, w, h = dsm.grid((0, 0, 10, 10))
    ground = np.arange(w * h, dtype=np.float32).reshape(h, w)

    assert (dsm.burn(ground, [], transform) == ground).all()


def test_sea_mask_marks_polygon_cells() -> None:
    transform, w, h = dsm.grid((0, 0, 20, 20))

    mask = dsm.sea_mask(box(0, 0, 10, 20), transform, (h, w))

    assert mask[:, :5].all() and not mask[:, 5:].any()
