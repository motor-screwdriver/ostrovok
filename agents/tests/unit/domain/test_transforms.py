import pytest

from odin_agents.domain.fold import Folded
from odin_agents.domain.transforms import (
    apply_transform,
    backoff_seconds,
    get_path,
    is_known_transform,
    to_scalar,
    value_changed,
)

RESP = {"result": {"distance_m": 120.5, "tags": {"dog": "yes"}, "months": [4, 5], "zero": 0}, "source": "osm"}


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("result.distance_m", 120.5),
        ("result.tags.dog", "yes"),
        ("result.zero", 0),
        ("result.missing", None),
        ("result.tags.dog.deeper", None),
        ("source", "osm"),
        ("", None),
    ],
)
def test_get_path_table(path: str, expected: object) -> None:
    assert get_path(RESP, path) == expected


@pytest.mark.parametrize(
    ("name", "value", "expected"),
    [
        (None, 12, 12),
        ("osm_yesno", "yes", True),
        ("osm_yesno", "leashed", True),
        ("osm_yesno", "No", False),
        ("osm_yesno", "maybe", None),
        ("osm_yesno", None, None),
        ("lte:500", 500, True),  # граница включительно
        ("lte:500", 500.1, False),
        ("gte:3", 3, True),
        ("gte:3", 2.9, False),
        ("lte:500", "far", None),
        ("lte:500", True, None),
        ("not", True, False),
        ("not", False, True),
        ("not", "x", None),
        ("eq:good", "Good", True),
        ("eq:good", "fair", False),
        ("eq:4", 4, True),
        ("eq:good", None, None),
    ],
)
def test_apply_transform_table(name: str | None, value: object, expected: object) -> None:
    assert apply_transform(name, value) == expected


@pytest.mark.parametrize("name", ["lte:abc", "between:1", "gte:", "eq:", "foo"])
def test_unknown_or_malformed_transform_rejected(name: str) -> None:
    assert is_known_transform(name) is False
    with pytest.raises(ValueError, match="transform"):
        apply_transform(name, 1)


@pytest.mark.parametrize(
    ("value", "expected"),
    [([4, 5], None), ({"a": 1}, None), (3, 3), ("x", "x"), (True, True), (None, None), (float("nan"), None)],
)
def test_to_scalar_rejects_non_scalars(value: object, expected: object) -> None:
    assert to_scalar(value) == expected


@pytest.mark.parametrize(("attempts", "jitter", "expected"), [(1, 0.5, 5), (2, 0.5, 10), (3, 0.0, 16), (20, 1.0, 720)])
def test_backoff_is_exponential_with_bounded_jitter(attempts: int, jitter: float, expected: float) -> None:
    assert backoff_seconds(attempts, jitter) == pytest.approx(expected)


def _f(value: object, status: str = "known") -> Folded:
    return Folded(value, {}, 0.9, status, False, None, [], None)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("prev", "new", "changed"),
    [
        (None, _f(True), True),  # первой записи — история
        ((True, "known"), _f(True), False),  # повтор того же значения
        ((True, "known"), _f(False), True),
        ((True, "known"), _f(True, "conflict"), True),
        ((1, "known"), _f(True), True),  # 1 и True — разные значения
        ((15, "known"), _f(15.0), False),
    ],
)
def test_value_changed(prev: tuple[object, str] | None, new: Folded, changed: bool) -> None:
    assert value_changed(prev, new) is changed


MONTHS = {"result": {"months": [{"temp_c": 10.0, "sunny_days": 20}, {"temp_c": 20.0}, {"sunny_days": 5}]}}


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("result.months.0.temp_c", 10.0),
        ("result.months.1.temp_c", 20.0),
        ("result.months.7.temp_c", None),
        ("result.months.*.temp_c", [10.0, 20.0]),  # элементы без поля пропускаются
        ("result.months.*.nope", None),
        ("result.months.x", None),
    ],
)
def test_get_path_list_index_and_wildcard(path: str, expected: object) -> None:
    assert get_path(MONTHS, path) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [([10.0, 20.0], 15.0), ([1, True, "x"], 1.0), ([], None), ("abc", None), ([10.04, 10.0], 10.0)],
)
def test_mean_transform(value: object, expected: object) -> None:
    assert apply_transform("mean", value) == expected
