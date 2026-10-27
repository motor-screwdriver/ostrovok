import pytest

from odin_data.domain.noise_check import agreement, lden


def test_lden_weights_evening_and_night() -> None:
    assert lden(60, 60, 60) == pytest.approx(66.4, abs=0.05)  # +5 вечер, +10 ночь: равные уровни дают +6.4
    assert lden(70, 50, 40) == pytest.approx(67.1, abs=0.05)  # день доминирует


def test_agreement_counts_false_quiet_and_bias_sign() -> None:
    pairs = [(60.0, 58.0), (55.0, 52.0), (62.0, 45.0), (48.0, 47.0), (70.0, 69.0)]  # (датчик, карта), ночь

    a = agreement(2017, "ln", pairs)

    assert a.n == 5 and a.bias_db < 0  # карта занижает
    assert (a.map_quiet, a.false_quiet) == (2, 1)  # 45 и 47 «тихо» по карте; на 62 дБ датчик шумно
    assert a.mae_db == pytest.approx((2 + 3 + 17 + 1 + 1) / 5)
    assert a.residual_p90 > a.residual_p50 > 0
