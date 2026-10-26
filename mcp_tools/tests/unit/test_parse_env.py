import pytest

from odin_mcp.domain import parse_env as pe


def test_xvpca_picks_nearest_station_with_latest_hour_per_pollutant():
    base = {"unitats": "ug/m3", "data": "2026-10-23T00:00:00.000"}
    near = {**base, "nom_estacio": "Near", "latitud": "41.39", "longitud": "2.17"}
    far = {**base, "nom_estacio": "Far", "latitud": "41.45", "longitud": "2.25"}
    rows = [
        {**far, "contaminant": "NO2", "h01": "90"},
        {**near, "contaminant": "NO2", "h01": "10", "h02": "20", "h03": None},
        {**near, "contaminant": "PM2.5", "h01": "8"},
        {**near, "contaminant": "CO", "h01": "1"},  # не наш загрязнитель
    ]

    r = pe.parse_xvpca(rows, 41.39, 2.17)

    assert (r["station"], r["no2"], r["pm25"], r["distance_m"]) == ("Near", 20.0, 8.0, 0)


def test_xvpca_newer_day_wins_even_if_earlier_hour():
    row = {"nom_estacio": "S", "unitats": "ug/m3", "contaminant": "NO2", "latitud": "41.39", "longitud": "2.17"}
    rows = [
        {**row, "data": "2026-10-22T00:00:00.000", "h24": "50"},
        {**row, "data": "2026-10-23T00:00:00.000", "h01": "12"},
    ]

    assert pe.parse_xvpca(rows, 41.39, 2.17)["no2"] == 12.0


@pytest.mark.parametrize(
    "rows",
    [[], {"error": 1}, [{"contaminant": "NO2", "unitats": "mg/m3", "latitud": "41", "longitud": "2", "h01": "1"}]],
)
def test_xvpca_no_usable_rows_raises_value_error(rows):
    with pytest.raises(ValueError, match="XVPCA"):
        pe.parse_xvpca(rows, 41.39, 2.17)


def test_xvpca_station_too_far_raises():
    row = {
        "nom_estacio": "S",
        "unitats": "ug/m3",
        "contaminant": "NO2",
        "latitud": "42.5",
        "longitud": "2.17",
        "data": "d",
        "h01": "5",
    }

    with pytest.raises(ValueError, match="дальше"):
        pe.parse_xvpca([row], 41.39, 2.17)


def test_open_meteo_air_maps_fields_and_drops_negative_or_garbage():
    r = pe.parse_open_meteo_air({"current": {"pm10": 12, "pm2_5": "x", "nitrogen_dioxide": -1, "ozone": 30.5}})

    assert r == {"no2": None, "pm10": 12.0, "pm25": None, "o3": 30.5, "so2": None}


@pytest.mark.parametrize("data", [None, {}, {"current": []}, []])
def test_open_meteo_air_unexpected_schema_raises(data):
    with pytest.raises(ValueError):
        pe.parse_open_meteo_air(data)


def test_openaq_skips_empty_locations_and_maps_sensors():
    locs = {
        "results": [
            {"id": 1, "sensors": []},
            {"id": 2, "name": "B", "distance": 500, "sensors": [{"id": 9, "parameter": {"name": "NO2"}}]},
        ]
    }
    latest = {1: {"results": []}, 2: {"results": [{"sensorsId": 9, "value": 33}, {"sensorsId": 77, "value": 5}]}}

    r = pe.parse_openaq(locs, latest)

    assert (r["station"], r["no2"], r["pm25"]) == ("B", 33.0, None)


def test_openaq_nothing_with_data_raises():
    with pytest.raises(ValueError):
        pe.parse_openaq({"results": [{"id": 1, "sensors": []}]}, {1: {"results": []}})


def test_climate_months_averages_over_years_and_sunny_day_share():
    days = ["2024-01-01", "2024-01-02", "2025-01-01", "2025-01-02"]
    daily = {
        "daily": {
            "time": days,
            "temperature_2m_mean": [10, 12, None, 14],
            "precipitation_sum": [2, 0, 4, 2],
            "sunshine_duration": [30000, 10000, 36000, None],
            "daylight_duration": [40000] * 4,
        }
    }

    (jan,) = pe.climate_months(daily, years=2)

    assert jan == {
        "month": 1,
        "temp_c": 12.0,
        "sunny_days": 1.0,
        "precip_mm": 4.0,
    }  # 2 солнечных дня за 2 года; осадки 8 мм / 2


def test_sea_months_threshold_and_empty_point_on_land():
    data = {
        "hourly": {
            "time": ["2025-07-01T00:00", "2025-07-01T01:00", "2025-01-01T00:00"],
            "sea_surface_temperature": [24.0, 26.0, 12.0],
        }
    }

    months, warm = pe.sea_months(data, 21)

    assert months == [{"month": 1, "temp_c": 12.0}, {"month": 7, "temp_c": 25.0}] and warm == [7]
    with pytest.raises(ValueError, match="не у моря"):
        pe.sea_months({"hourly": {"time": ["2025-07-01T00:00"], "sea_surface_temperature": [None]}}, 21)


@pytest.mark.parametrize(
    ("status", "expected"),
    [("Excellent", "excellent"), ("Poor", "poor"), (" good ", "good")],
)
def test_bathing_quality_normalizes_status(status, expected):
    data = {
        "features": [
            {"attributes": {"bathingWaterName": " X ", "latitude": 41.38, "longitude": 2.19, "qualityStatus": status}}
        ]
    }

    r = pe.bathing_quality(data, 41.38, 2.19)

    assert r["quality"] == expected and r["beach"] == "X"


@pytest.mark.parametrize("status", ["Not classified", ""])
def test_bathing_quality_skips_unclassified(status):
    feats = [
        {"attributes": {"latitude": 41.381, "longitude": 2.19, "qualityStatus": status, "bathingWaterName": "Near"}},
        {"attributes": {"latitude": 41.40, "longitude": 2.2, "qualityStatus": "Good", "bathingWaterName": "Far"}},
    ]

    assert pe.bathing_quality({"features": feats}, 41.38, 2.19)["beach"] == "Far"
    with pytest.raises(ValueError):
        pe.bathing_quality({"features": feats[:1]}, 41.38, 2.19)


def test_bathing_quality_nearest_of_two_and_none():
    feats = [
        {"attributes": {"latitude": 41.40, "longitude": 2.2, "qualityStatus": "Good", "bathingWaterName": "Far"}},
        {"attributes": {"latitude": 41.381, "longitude": 2.19, "qualityStatus": "Poor", "bathingWaterName": "Near"}},
    ]

    assert pe.bathing_quality({"features": feats}, 41.38, 2.19)["beach"] == "Near"
    with pytest.raises(ValueError):
        pe.bathing_quality({"features": []}, 41.38, 2.19)


def test_climate_months_counts_tropical_nights_per_year_when_minimum_present():
    days = ["2024-08-01", "2024-08-02", "2025-08-01", "2025-08-02"]
    daily = {
        "daily": {
            "time": days,
            "temperature_2m_mean": [26, 25, 27, 24],
            "temperature_2m_min": [21.5, 19.9, 20.0, None],
            "precipitation_sum": [0, 0, 0, 0],
            "sunshine_duration": [40000] * 4,
            "daylight_duration": [50000] * 4,
        }
    }

    (aug,) = pe.climate_months(daily, years=2)

    assert aug["tropical_nights"] == 1.0  # 21.5 и 20.0 — душные, 19.9 нет, пропуск не считается; 2 ночи / 2 года
