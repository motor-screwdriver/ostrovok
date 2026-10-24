import pytest

from odin_mcp.domain.eaqi import eaqi


@pytest.mark.parametrize(
    ("conc", "category"),
    [
        ({"pm25": 9.99}, "good"),
        ({"pm25": 10.0}, "fair"),  # ровно на границе — следующая категория
        ({"no2": 89.9}, "fair"),
        ({"no2": 90.0}, "moderate"),
        ({"pm10": 50.0}, "poor"),
        ({"o3": 240.0}, "very_poor"),
        ({"so2": 2000.0}, "very_poor"),  # extremely poor → very_poor
    ],
)
def test_eaqi_category_boundaries(conc, category):
    assert eaqi(conc)[1] == category


def test_eaqi_worst_pollutant_wins():
    index, category = eaqi({"pm25": 5.0, "no2": 100.0, "pm10": None})
    assert category == "moderate"
    assert 40 <= index < 60


def test_eaqi_no_values_returns_none():
    assert eaqi({"pm25": None, "co": 3.0}) is None


def test_eaqi_index_capped_at_500():
    assert eaqi({"pm10": 99999.0})[0] == 500.0
