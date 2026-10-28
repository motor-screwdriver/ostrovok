"""Поиск отеля по названию: значимые слова запроса целиком входят в имя отеля."""

from odin_api.domain.hotel_names import explained, name_hits

NAMES = [
    ("w", "Hotel W Barcelona - *Edifici Vela"),
    ("arts", "Hotel Arts Barcelona"),
    ("cg", "Hotel Catalonia Park Güell"),
    ("h10", "H10 Metropolitan"),
    ("n54", "Hotel 54 Barceloneta"),
]


def test_all_significant_query_words_in_hotel_name_hit() -> None:
    assert name_hits("W Barcelona", NAMES) == ["w"]
    assert name_hits("отель Catalonia Park Güell", NAMES) == ["cg"]
    assert name_hits("Arts", NAMES) == ["arts"]
    assert name_hits("H10", NAMES) == ["h10"]  # «h» и «10» — токены имени
    assert name_hits("Catalonia", NAMES) == ["cg"]


def test_barcelona_alone_or_feature_words_do_not_hit() -> None:
    assert name_hits("Barcelona", NAMES) == []
    assert name_hits("отель у моря", NAMES) == []
    assert name_hits("тихий отель", NAMES) == []
    assert name_hits("отель на 5 этаже", NAMES) == []


def test_explained_removes_the_matched_fragment() -> None:
    assert explained(["catalonia park guell"], "catalonia park guell") == []
    assert explained(["тихая сторона", "catalonia park guell"], "catalonia park guell") == ["тихая сторона"]
