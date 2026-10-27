import pytest

from odin_api.domain.compare import CellIn, compare_rows
from odin_api.domain.labels import format_value, unit_label


def cell(hotel, code="quiet_side", value=True, status="known", conf=0.9, label=None):
    return CellIn(hotel, code, code.title(), None, value, {}, status, conf, label)


def test_compare_rows_equal_values_do_not_differ():
    rows = compare_rows(["a", "b"], [cell("a"), cell("b")])

    assert rows[0]["differs"] is False


@pytest.mark.parametrize(
    ("b_value", "b_status"),
    [(False, "known"), (True, "stale"), (True, "conflict")],
)
def test_compare_rows_different_value_or_status_differs(b_value, b_status):
    rows = compare_rows(["a", "b"], [cell("a"), cell("b", value=b_value, status=b_status)])

    assert rows[0]["differs"] is True


def test_compare_rows_missing_hotel_gets_unknown_cell_and_differs():
    rows = compare_rows(["a", "b"], [cell("a")])

    assert rows[0]["cells"][1] == {"hotel_id": "b", "value": None, "details": {}, "status": "unknown",
                                   "confidence": 0.0, "unit_label": None}  # fmt: skip
    assert rows[0]["differs"] is True


def test_compare_rows_cells_follow_hotel_order_and_pick_best_unit():
    cells = [cell("a", value=False, conf=0.4, label="восток"), cell("a", value=True, conf=0.9, label="запад"),
             cell("b")]  # fmt: skip

    row = compare_rows(["b", "a"], cells)[0]

    assert [c["hotel_id"] for c in row["cells"]] == ["b", "a"]
    assert row["cells"][1]["unit_label"] == "запад"


def test_compare_rows_known_beats_unknown_even_with_lower_confidence():
    cells = [cell("a", value=None, status="unknown", conf=0.99), cell("a", value=True, status="known", conf=0.3)]

    assert compare_rows(["a"], cells)[0]["cells"][0]["value"] is True


def test_compare_rows_differing_rows_come_first():
    cells = [cell("a", "aaa"), cell("b", "aaa"), cell("a", "zzz", value=1), cell("b", "zzz", value=2)]

    assert [r["feature_code"] for r in compare_rows(["a", "b"], cells)] == ["zzz", "aaa"]


@pytest.mark.parametrize(
    ("level", "details", "expected"),
    [
        ("hotel", {"from_floor": 5}, None),
        ("facade", {"from_floor": 5}, "западный фасад, с 5-го этажа"),
        ("facade", {}, "западный фасад"),
        ("facade", {"from_floor": 0}, "западный фасад"),
        ("facade", {"from_floor": True}, "западный фасад"),
    ],
)
def test_unit_label_mentions_floor_only_for_facades(level, details, expected):
    assert unit_label(level, "западный фасад", details) == expected


@pytest.mark.parametrize(
    ("value", "unit", "expected"),
    [(None, None, "нет данных"), (True, None, "да"), (False, None, "нет"), (8, "min", "8 мин"), (8.0, None, "8"),
     (8.25, "дБ", "8,2 дБ"), ("excellent", None, "отличное"), ("Platja", None, "Platja")],
)  # fmt: skip
def test_format_value_by_type(value, unit, expected):
    assert format_value(value, unit) == expected
