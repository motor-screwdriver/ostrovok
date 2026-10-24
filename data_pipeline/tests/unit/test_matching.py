import pytest

from odin_data.domain.matching import (
    Candidate,
    address_key,
    match_by_address,
    match_points,
    name_similarity,
    normalize_name,
    point_score,
)


@pytest.mark.parametrize(
    ("raw", "norm"),
    [
        ("Hotel Arts Barcelona", "arts"),
        ("H10 Casanova", "h10 casanova"),
        ("Hostal Fontanella", "fontanella"),
        ("Hôtel Ñandú & Spa", "nandu"),
        ("", ""),
    ],
)
def test_normalize_name_drops_accents_and_stopwords(raw: str, norm: str) -> None:
    assert normalize_name(raw) == norm


@pytest.mark.parametrize(
    ("a", "b", "low", "high"),
    [
        ("Hotel Arts Barcelona", "Arts Barcelona", 0.99, 1.0),
        ("Grand Hotel Central", "Hotel Central", 0.85, 1.0),  # одно имя содержится в другом
        ("Hotel Arts", "Hotel Majestic", 0.0, 0.4),
        ("Hotel", "Hostal", 0.0, 0.0),  # после стоп-слов пусто — не совпадение
    ],
)
def test_name_similarity_ranges(a: str, b: str, low: float, high: float) -> None:
    assert low <= name_similarity(a, b) <= high


@pytest.mark.parametrize(
    ("sim", "dist", "matched"),
    [(0.9, 10, True), (0.9, 150, True), (0.9, 150.1, False), (0.5, 20, True), (0.5, 30, False), (0.3, 5, False)],
)
def test_point_score_thresholds(sim: float, dist: float, matched: bool) -> None:
    assert (point_score(sim, dist) is not None) is matched


@pytest.mark.parametrize(
    ("street", "number", "key"),
    [("Carrer de Balmes", "142-146", "balmes 142"), ("Calle Balmes", "142", "balmes 142"), ("Balmes", None, None)],
)
def test_address_key_normalizes_street_and_number(street: str, number: str | None, key: str | None) -> None:
    assert address_key(street, number) == key


def test_match_points_one_to_one_best_score_wins() -> None:
    masters = [Candidate("osm", "n1", "Hotel Arts", 0, 0), Candidate("osm", "n2", "Hotel Arts Annex", 300, 0)]
    others = [
        Candidate("overture", "a", "Arts Barcelona", 5, 0),
        Candidate("overture", "b", "Hotel Arts", 40, 0),
    ]

    result = match_points(masters, others)

    assert set(result) == {0}
    assert result[0].candidate.source_id == "a"
    assert result[0].distance_m == 5.0


def test_match_points_far_or_missing_coords_not_matched() -> None:
    masters = [Candidate("osm", "n1", "Hotel Arts", 0, 0)]
    others = [Candidate("overture", "a", "Hotel Arts", 1000, 0), Candidate("x", "b", "Hotel Arts")]

    assert match_points(masters, others) == {}


def test_match_by_address_same_address_similar_name() -> None:
    masters = [Candidate("osm", "n1", "Hotel Suizo", 0, 0, address_key="angel 12")]
    others = [
        Candidate("tourism_registry", "HB-2", "Suizo", address_key="angel 12"),
        Candidate("tourism_registry", "HB-3", "Majestic", address_key="angel 12"),
    ]

    result = match_by_address(masters, others)

    assert result[0].candidate.source_id == "HB-2"
    assert result[0].distance_m is None


def test_match_by_address_different_address_needs_near_identical_name() -> None:
    masters = [Candidate("osm", "n1", "Hotel Suizo", 0, 0, address_key="angel 12")]
    others = [Candidate("tourism_registry", "HB-9", "Suiza", address_key="colon 2")]

    assert match_by_address(masters, others) == {}
