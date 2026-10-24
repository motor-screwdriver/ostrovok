import pytest

from odin_mcp.domain.sun import sun_azimuths

BCN = (41.38, 2.17)


@pytest.mark.parametrize(("month", "expected"), [(6, 302.0), (12, 238.0), (3, 268.0), (9, 274.0)])
def test_sunset_azimuth_barcelona_matches_reference(month, expected):
    assert sun_azimuths(*BCN, "sunset", [month])[month] == pytest.approx(expected, abs=2.0)


@pytest.mark.parametrize(("month", "expected"), [(6, 58.0), (12, 121.0)])
def test_sunrise_azimuth_barcelona_matches_reference(month, expected):
    assert sun_azimuths(*BCN, "sunrise", [month])[month] == pytest.approx(expected, abs=2.0)


def test_sun_azimuths_polar_night_month_is_skipped():
    assert 12 not in sun_azimuths(80.0, 15.0, "sunset", [12])
