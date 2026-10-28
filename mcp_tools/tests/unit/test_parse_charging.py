"""Open Charge Map: рабочие зарядки в радиусе, ближайшие первыми; мусор и нерабочие отбрасываются."""

import pytest

from odin_mcp.domain.parse_charging import parse_chargers

LAT, LON = 41.39, 2.17


def poi(dlat: float, status: int | None = 50, points: int | None = 2, title: str = "P") -> dict:
    p = {"AddressInfo": {"Title": title, "Latitude": LAT + dlat, "Longitude": LON}, "NumberOfPoints": points}
    return p if status is None else {**p, "StatusTypeID": status}


def test_working_points_in_radius_nearest_first():
    data = [poi(0.004, title="far"), poi(0.001, title="near"), poi(0.002, status=100), poi(0.003, status=None)]

    found = parse_chargers(data, LAT, LON, 500)

    assert [c.name for c in found] == ["near", "P", "far"]  # 100 — не работает; статус не указан — считаем
    assert found[0].distance_m == pytest.approx(111.3, abs=0.5) and found[0].points == 2


def test_outside_radius_and_broken_rows_are_skipped():
    assert (
        parse_chargers([poi(0.01), {"AddressInfo": None}, "x", {"AddressInfo": {"Latitude": "?"}}], LAT, LON, 500) == []
    )


def test_not_a_list_is_a_source_failure():
    with pytest.raises(ValueError):
        parse_chargers({"error": "bad key"}, LAT, LON, 500)
