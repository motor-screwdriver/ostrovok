"""M8/L1/M6/L6: настоящее время и порядок слов, «не у дороги», альтернативы «или», «дальше радиуса», даты поездки."""

from datetime import date

import pytest

from odin_api.domain.compare import CellIn, compare_rows
from odin_api.domain.explain import Fact, template
from odin_api.domain.labels import format_beyond, trip_phrase
from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.qu_or import attach_or_groups
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.qu_text import tokenize
from odin_api.domain.scoring import best_match, evaluate, rank, score_candidate
from odin_api.domain.trip import Trip, for_trip, make_trip, season_share


def uv(code, value=True, *, status="known", conf=0.9, unit_id="u1", details=None):
    return UnitValue(unit_id, "hotel", "отель", code, value, details or {}, conf, status, (f"o-{unit_id}-{code}",))


def cond(code, op="eq", value=True, group=None):
    return Condition(feature_code=code, op=op, value=value, group=group)


# ---------- M8: разбор запроса ----------
@pytest.mark.parametrize(
    "text",
    [
        "ночью работает аптека",
        "аптека работает ночью",
        "ночью открытая аптека",
        "работающая ночью аптека",
        "аптека открыта круглосуточно",
        "ночью работала аптека",
    ],
)
def test_night_pharmacy_in_present_tense_and_any_word_order(full_catalog, districts, text):
    parsed = parse_rules(text, full_catalog, districts)

    assert [(c.feature_code, c.op) for c in parsed.must] == [("night_pharmacy", "lte")] and parsed.unmapped == []


def test_plain_pharmacy_stays_pharmacy_nearby(full_catalog, districts):
    parsed = parse_rules("аптека рядом", full_catalog, districts)

    assert [c.feature_code for c in parsed.must] == ["pharmacy_nearby"]


@pytest.mark.parametrize(
    "text",
    ["не у дороги", "не у главной дороги", "подальше от дороги", "не рядом с дорогой", "не у трассы", "не на дороге"],
)
def test_not_by_the_road_maps_to_quiet_side(full_catalog, districts, text):
    parsed = parse_rules(text, full_catalog, districts)

    assert [(c.feature_code, c.value) for c in parsed.must] == [("quiet_side", True)]


@pytest.mark.parametrize("text", ["не у кладбища", "отель не рядом с вокзалом", "не у озера, тихо"])
def test_unknown_negation_never_vanishes_silently(full_catalog, districts, text):
    parsed = parse_rules(text, full_catalog, districts)

    covered = " ".join([*(c.source_text or "" for c in parsed.must), *parsed.unmapped])
    assert all(w in covered for w in ("кладбища", "вокзалом", "озера") if w in text)


def test_or_makes_one_group_of_alternatives(full_catalog, districts):
    parsed = parse_rules("бассейн или завтрак", full_catalog, districts)

    assert [(c.feature_code, c.group) for c in parsed.must] == [("pool", "or1"), ("breakfast", "or1")]


def test_or_chain_and_separate_clauses(full_catalog, districts):
    parsed = parse_rules("тихо, бассейн либо завтрак или парк рядом", full_catalog, districts)

    groups = {c.feature_code: c.group for c in parsed.must}
    assert groups["quiet_side"] is None and groups["pool"] == groups["breakfast"] == "or1"


def test_and_stays_and(full_catalog, districts):
    parsed = parse_rules("бассейн и завтрак", full_catalog, districts)

    assert [c.group for c in parsed.must] == [None, None]


def test_tz_example_is_unchanged(full_catalog, districts):
    parsed = parse_rules("тихая сторона с видом на закат недалеко от моря", full_catalog, districts)

    assert [(c.feature_code, c.op, c.value, c.group) for c in parsed.must] == [
        ("quiet_side", "eq", True, None),
        ("sunset_view", "eq", True, None),
        ("walk_to_beach", "lte", 15, None),
    ]


def test_or_for_llm_answer_is_attached_by_source_text():
    parsed = ParsedQuery(must=[
        Condition(feature_code="pool", op="eq", value=True, source_text="бассейн"),
        Condition(feature_code="breakfast", op="eq", value=True, source_text="завтрак"),
        Condition(feature_code="quiet_side", op="eq", value=True, source_text="тихо"),
    ])  # fmt: skip

    out = attach_or_groups(parsed, tokenize("бассейн или завтрак и тихо"))

    assert [c.group for c in out.must] == ["or1", "or1", None]


# ---------- M8: скоринг альтернатив ----------
def test_or_group_needs_any_alternative_not_all():
    q = ParsedQuery(must=[cond("pool", group="or1"), cond("breakfast", group="or1")])
    only_pool = Candidate("h1", "A", (uv("pool", True), uv("breakfast", False)))
    neither = Candidate("h2", "B", (uv("pool", False), uv("breakfast", False)))
    unknown = Candidate("h3", "C", (uv("pool", False), uv("breakfast", None, status="unknown")))

    ranked = {c.hotel_id: score_candidate(c, q) for c in (only_pool, neither, unknown)}

    assert ranked["h1"] is not None and ranked["h1"].score == 0.9
    assert ranked["h2"] is not None and ranked["h2"].matched_count == 0  # обе альтернативы известно не подходят
    assert ranked["h3"] is not None and ranked["h3"].score == 0.0  # одна неизвестна — отель не отсекаем
    assert len(ranked["h1"].matches) == 2  # в выдаче видны обе альтернативы


def test_and_of_same_conditions_still_requires_both():
    q = ParsedQuery(must=[cond("pool"), cond("breakfast")])

    assert score_candidate(Candidate("h1", "A", (uv("pool", True), uv("breakfast", False))), q).matched_count == 1


# ---------- L1: «дальше радиуса» ----------
def beyond(value=1500):
    return uv("night_pharmacy", value, details={"beyond_radius": True})


@pytest.mark.parametrize(
    ("op", "threshold", "expected"),
    [("lte", 2000, "mismatch"), ("lte", 800, "mismatch"), ("gte", 1000, "match"), ("gte", 3000, "unknown")],
)
def test_beyond_radius_value_means_farther_than_radius(op, threshold, expected):
    assert evaluate(cond("night_pharmacy", op, threshold), beyond()) == expected


def test_beyond_radius_text_is_farther_than_one_and_half_km():
    fact = Fact(
        "night_pharmacy", "Дежурная аптека ночью", "mismatch", 1500, "m", {"beyond_radius": True}, None, ("o1",)
    )

    assert format_beyond(1500, "m") == "дальше 1,5 км" and "дальше 1,5 км" in template([fact])[0]


def test_map_layer_absent_value_is_not_shown_as_zero_db():
    """«Слой досуга не выделяет фасад» — текстом, а не «0 дБ»: ноль — это отсутствие источника."""
    fact = Fact(
        "night_leisure_noise",
        "Шум ночных заведений",
        "match",
        0,
        "dB",
        {"map_layer_absent": True},
        None,
        ("o1",),
        ("bcn_noise_map",),
    )

    text = template([fact])[0]
    assert "0 дБ" not in text and "заведения досуга не шумят на фасад" in text
    assert "по официальной карте шума" in text
    assert (
        evaluate(
            cond("night_leisure_noise", "lte", 45), uv("night_leisure_noise", 0, details={"map_layer_absent": True})
        )
        == "match"
    )


# ---------- M6: даты поездки ----------
def test_make_trip_variants():
    assert make_trip(None, None) is None
    assert make_trip("2026-07-03", None) == Trip(date(2026, 7, 3), date(2026, 7, 3))
    assert make_trip("2026-07-30", "2026-07-02") == Trip(date(2026, 7, 2), date(2026, 7, 30))
    assert make_trip("2026-12-28", "2027-01-03").months() == (12, 1)


def sea(months):
    return uv("warm_sea_months", len(months), details={"months": months})


def test_season_share_and_phrase():
    july, winter = Trip(date(2026, 7, 1), date(2026, 7, 5)), Trip(date(2026, 1, 5), date(2026, 1, 9))

    assert season_share({"months": [6, 7, 8, 9]}, july) == 1.0
    assert season_share({"months": [6, 7, 8, 9]}, winter) == 0.0
    assert season_share({}, july) is None
    assert trip_phrase([7]) == "в июле" and trip_phrase([7, 8]) == "в июле–августе"


def test_warm_sea_in_season_matches_and_explains_month():
    c = cond("warm_sea_months", "gte", 4)
    m = best_match(c, True, [sea([6, 7, 8, 9])], None, Trip(date(2026, 7, 1), date(2026, 7, 5)))
    fact = Fact(m.feature_code, "Тёплое море", m.status, m.value, None, m.details, None, ("o1",))

    assert m.status == "match" and m.confidence == 0.9
    assert "в июле — в сезон" in template([fact])[0]


def test_warm_sea_out_of_season_is_mismatch_and_partial_lowers_confidence():
    c = cond("warm_sea_months", "gte", 4)
    out = best_match(c, True, [sea([6, 7, 8, 9])], None, Trip(date(2026, 1, 5), date(2026, 1, 9)))
    part = best_match(c, True, [sea([6, 7, 8, 9])], None, Trip(date(2026, 9, 20), date(2026, 10, 5)))
    no_trip = best_match(c, True, [sea([6, 7, 8, 9])])

    assert out.status == "mismatch" and part.status == "match" and part.confidence == 0.45
    assert no_trip.status == "match" and no_trip.confidence == 0.9  # без дат ничего не меняется


def test_negative_wish_is_not_judged_by_season():
    m = best_match(cond("sunset_view", value=False), True, [uv("sunset_view", False, details={"months": [6]})], None,
                   Trip(date(2026, 1, 1), date(2026, 1, 2)))  # fmt: skip

    assert m.status == "match"


def test_climate_uses_temperature_of_trip_months():
    temps = [8.0, 10, 12, 14, 17, 22, 25, 25, 21, 18, 13, 10]
    value = uv("climate_by_month", 16.3, details={"temp_c": temps})
    july = for_trip(value, Trip(date(2026, 7, 1), date(2026, 7, 9)))

    assert july.value == 25 and july.details["trip_temp_c"] == 25
    assert (
        best_match(
            cond("climate_by_month", "gte", 20), True, [value], None, Trip(date(2026, 7, 1), date(2026, 7, 9))
        ).status
        == "match"
    )
    assert best_match(cond("climate_by_month", "gte", 20), True, [value]).status == "mismatch"


def test_rank_with_trip_drops_out_of_season_hotels():
    q = ParsedQuery(must=[cond("warm_sea_months", "gte", 4)])
    cands = [
        Candidate("h1", "A", (sea([6, 7, 8, 9]),)),
        Candidate("h2", "B", (uv("warm_sea_months", 4, details={"months": [5, 6]}),)),
    ]

    assert [r.hotel_id for r in rank(cands, q, 10, Trip(date(2026, 8, 1), date(2026, 8, 3)))] == ["h1"]
    assert len(rank(cands, q, 10)) == 2


# ---------- L6: сравнение ----------
def cell(label, value, conf, hib=None, status="known"):
    return CellIn("a", "f", "F", None, value, {}, status, conf, label, hib)


def test_compare_picks_good_unit_not_most_confident():
    quiet_w, loud_e = cell("западный фасад", True, 0.6), cell("восточный фасад", False, 0.95)

    c = compare_rows(["a"], [loud_e, quiet_w])[0]["cells"][0]

    assert (c["value"], c["unit_label"]) == (True, "западный фасад")


def test_compare_numbers_follow_higher_is_better_and_false_flag_for_bool():
    near, far = cell("запад", 5, 0.5, hib=False), cell("восток", 20, 0.9, hib=False)
    bad, good = cell("запад", True, 0.9, hib=False), cell("восток", False, 0.5, hib=False)

    assert compare_rows(["a"], [near, far])[0]["cells"][0]["value"] == 5
    assert compare_rows(["a"], [bad, good])[0]["cells"][0]["value"] is False
    assert compare_rows(["a"], [cell("a", 3, 0.5, hib=True), cell("b", 9, 0.4, hib=True)])[0]["cells"][0]["value"] == 9
