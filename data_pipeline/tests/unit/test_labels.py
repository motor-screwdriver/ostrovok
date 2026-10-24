import pytest

from odin_data.domain import labels as lb


@pytest.mark.parametrize(("db", "expected"), [(49.9, True), (50.0, False), (72.0, False), (None, None)])
def test_quiet_threshold_is_strictly_below_50_db(db: float | None, expected: bool | None) -> None:
    assert lb.quiet(db) is expected


@pytest.mark.parametrize(("a", "b", "diff"), [(350, 10, 20), (0, 180, 180), (90, 90, 0), (10, 350, 20)])
def test_angle_diff_wraps_around_north(a: float, b: float, diff: float) -> None:
    assert lb.angle_diff(a, b) == diff


@pytest.mark.parametrize(("dx", "dy", "az"), [(0, 1, 0), (1, 0, 90), (0, -1, 180), (-1, 0, 270)])
def test_bearing_known_directions(dx: float, dy: float, az: float) -> None:
    assert lb.bearing(dx, dy) == pytest.approx(az)


def test_sea_view_guess_requires_facade_toward_sea_and_short_distance() -> None:
    assert lb.sea_view_guess(facade_az=120, sea_bearing=150, sea_dist_m=400)
    assert not lb.sea_view_guess(facade_az=300, sea_bearing=150, sea_dist_m=400)  # фасад спиной к морю
    assert not lb.sea_view_guess(facade_az=150, sea_bearing=150, sea_dist_m=3000)  # слишком далеко


def test_sunset_guess_west_true_east_false() -> None:
    assert lb.sunset_guess(270)
    assert not lb.sunset_guess(90)


def test_walk_minutes_never_below_one_and_uses_detour() -> None:
    assert lb.walk_minutes(0) == 1
    assert lb.walk_minutes(800) == 13  # 800 * 1.3 / 80


def test_pets_synthetic_is_deterministic_and_mixed() -> None:
    values = [lb.pets_synthetic(f"hotel-{i}") for i in range(200)]
    assert values == [lb.pets_synthetic(f"hotel-{i}") for i in range(200)]
    assert 40 < sum(values) < 140


@pytest.mark.parametrize(
    ("source", "origin"),
    [("catastro", "same_source"), ("tourism_registry", "same_source"), ("bcn_noise_map_2017", "same_source"),
     ("estimate_orientation", "estimate"), ("synthetic_for_simulator", "synthetic"), ("wikidata_p1101", "independent"),
     ("что-то новое", "same_source")],
)  # fmt: skip
def test_origin_of_label_source_defaults_to_the_weakest_claim(source: str, origin: str) -> None:
    assert lb.origin_of(source) == origin
