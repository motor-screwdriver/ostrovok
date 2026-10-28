import pytest
from fakes import CATALOG, spec_of

from odin_agents.application.composite import rule_value, satisfied
from odin_agents.application.lexicon import match_lexicon, spec_from_entry, words
from odin_agents.application.new_feature import find_duplicate
from odin_agents.infrastructure.files import load_lexicon, load_specs

LEX = load_lexicon(CATALOG)


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("рядом зарядка для электромобиля", "ev_charging_nearby"),
        ("Нужна ЗАРЯДНАЯ станция для машины", "ev_charging_nearby"),
        ("где-нибудь поблизости аптека", "pharmacy_nearby"),
        ("хочу спортзал в шаговой доступности", "gym_nearby"),
        ("круглосуточный магазин", "late_night_shop"),
        ("пекарня со свежим хлебом", "bakery_nearby"),
        ("детская площадка", "playground_nearby"),
        ("EV charging", "ev_charging_nearby"),
        ("прокат велосипедов", "bike_rental_nearby"),
    ],
)
def test_match_lexicon_maps_phrase_to_entry(text, code) -> None:
    found = match_lexicon(text, LEX)

    assert found is not None and found["code"] == code


@pytest.mark.parametrize("text", ["", "рядом", "чтобы было хорошо", "нужен единорог"])
def test_match_lexicon_no_match_returns_none(text) -> None:
    assert match_lexicon(text, LEX) is None


def test_words_drops_stopwords_and_short_tokens() -> None:
    assert words("Рядом зарядка для электромобиля!") == ["зарядка", "электромобиля"]


def test_spec_from_entry_builds_distance_feature_with_threshold_in_query() -> None:
    entry = next(e for e in LEX if e["code"] == "ev_charging_nearby")

    spec = spec_from_entry(entry)

    h = spec.tool_hints[0]
    assert (h.tool, h.value_path) == ("city.ev_chargers", "result.nearest_m")  # OSM + Open Charge Map в одном
    assert h.if_none is not None and h.if_none.value == 2000
    assert (spec.query.default_op, spec.query.default_value, spec.value_schema.unit) == ("lte", 500, "m")
    assert "зарядка для электромобиля" in spec.query.synonyms_ru and "Open Charge Map" in spec.description_ru
    pharmacy = spec_from_entry(next(e for e in LEX if e["code"] == "pharmacy_nearby")).tool_hints[0]
    assert (pharmacy.tool, pharmacy.value_path, pharmacy.args["filter"]["tags"]) == (
        "geo.nearest",
        "result.distance_m",
        {"amenity": "pharmacy"},
    )


def test_find_duplicate_by_code_filter_or_synonym() -> None:
    existing = load_specs(CATALOG)
    ev = spec_from_entry(next(e for e in LEX if e["code"] == "playground_nearby"))
    same_filter = ev.model_copy(update={"code": "other_code"})
    kids = spec_of("kids_playground")
    twin = kids.model_copy(update={"code": "playground_nearby"})

    assert find_duplicate(ev, "", existing).code == "kids_playground"  # тот же OSM-фильтр
    assert find_duplicate(same_filter, "", existing).code == "kids_playground"
    assert find_duplicate(twin, "", [kids]).code == "kids_playground"
    assert find_duplicate(None, "хочу вид на море", existing).code == "sea_view"  # синоним
    assert find_duplicate(None, "аптека рядом", existing).code == "pharmacy_nearby"  # не ночная аптека


def test_find_duplicate_pharmacy_and_night_pharmacy_are_different_features() -> None:
    existing = load_specs(CATALOG)
    plain = spec_from_entry(next(e for e in LEX if e["code"] == "pharmacy_nearby"))

    assert find_duplicate(plain, "", [spec_of("night_pharmacy")]) is None  # тот же тег, но 24/7 — другой смысл
    assert find_duplicate(None, "рядом аптека", existing).code == "pharmacy_nearby"
    assert find_duplicate(None, "нужна ночная аптека", existing).code == "night_pharmacy"
    assert find_duplicate(None, "аптека ночью", existing).code == "night_pharmacy"


@pytest.mark.parametrize(
    ("code", "value", "ok"),
    [
        ("quiet_side", True, True),
        ("quiet_side", False, False),
        ("kids_playground", 250, True),
        ("kids_playground", 300, True),
        ("kids_playground", 301, False),
        ("kids_playground", None, None),
        ("bike_share_nearby", 0, False),
        ("bike_share_nearby", 2, True),
    ],
)
def test_satisfied_bool_and_threshold_semantics(code, value, ok) -> None:
    assert satisfied(spec_of(code), value) is ok


@pytest.mark.parametrize(
    ("oks", "expected"),
    [([True, True], True), ([True, False], False), ([None, False], False), ([True, None], None), ([None, None], None)],
)
def test_rule_value_false_dominates_missing_data(oks, expected) -> None:
    assert rule_value([{"ok": o} for o in oks]) is expected


@pytest.mark.parametrize("text", ["тихий бар внизу", "ресторан в отеле", "бар на крыше", "аптека на территории"])
def test_match_lexicon_in_hotel_object_is_not_nearby_distance_feature(text) -> None:
    assert match_lexicon(text, LEX) is None


def test_match_lexicon_short_word_matches_whole_word_only() -> None:
    assert match_lexicon("бар рядом", LEX)["code"] == "bar_nearby"
    assert match_lexicon("хочу в барселону", LEX) is None


def test_find_duplicate_matches_whole_words_not_substrings() -> None:
    base = spec_of("sea_view")
    query = base.query.model_copy(update={"synonyms_ru": ["pool"]})
    pool = base.model_copy(update={"code": "pool", "title_ru": "Бассейн", "query": query})
    bar = spec_of("pharmacy_nearby")

    assert find_duplicate(None, "нужен pool", [pool]).code == "pool"
    assert find_duplicate(None, "нужна whirlpool ванна", [pool]) is None
    assert find_duplicate(None, "аптека на территории отеля", [bar]) is None
