from odin_data.domain.review_noise import HotelReviews, bands, complaint_kinds, contrast


def test_complaints_skip_negation_and_split_street_from_inner():
    assert complaint_kinds("Ночью шумно, под окнами бары") == (True, False)
    assert complaint_kinds("Плохая шумоизоляция, слышно соседей") == (False, True)
    assert complaint_kinds("Рядом Рамбла, но шум не доносится. Хорошая шумоизоляция") == (False, False)
    assert complaint_kinds("Чисто, уютно") == (False, False)


def test_contrast_finds_louder_hotels_complain_more():
    loud = [HotelReviews(70.0, 10, 3, 1) for _ in range(10)]
    quiet = [HotelReviews(55.0, 10, 1, 1) for _ in range(10)]
    street, inner = contrast(loud + quiet, "street"), contrast(loud + quiet, "inner")
    assert (street.loud_rate, street.quiet_rate, round(street.ratio, 6)) == (0.3, 0.1, 3.0)
    assert street.p_value < 0.01 < inner.p_value and inner.ratio == 1.0
    assert [b["street"] for b in bands(loud + quiet)] == [0, 10, 0, 30]
