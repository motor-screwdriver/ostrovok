from odin_data.domain.ostrovok_labels import labels
from odin_data.infrastructure.ostrovok import parse_facts


def test_card_says_only_what_it_says():
    amenities = frozenset({"полотенца для пляжа/бассейна", "парковка рядом с отелем", "завтрак «шведский стол»",
                           "размещение с домашними животными не допускается"})  # fmt: skip
    got = labels(4.0, amenities, ("номер standard с видом на море sea-view",))
    assert ("hotel", "pool", True) not in got
    assert ("hotel", "parking", True) not in got
    assert {("hotel", "stars_official", 4), ("hotel", "breakfast", True), ("hotel", "pets_allowed", False),
            ("any", "sea_view", True)} <= set(got)  # fmt: skip


def test_explicit_no_and_room_amenities():
    got = labels(
        None, frozenset({"парковка отсутствует", "открытый бассейн"}), ("double soundproofing,blackout-blinds",)
    )
    assert {("hotel", "parking", False), ("hotel", "pool", True), ("hotel", "soundproofing", True),
            ("hotel", "blackout_curtains", True)} == set(got)  # fmt: skip


def test_parse_facts():
    html = (
        '"starRating": {"@type": "Rating", "ratingValue": "3"} "amenityGroups":[{"amenities":['
        '{"amenityId":1,"name":"Завтрак"}]}] x "mainName":"Номер Deluxe"},"roomAmenityData":["sea-view"]'
    )
    f = parse_facts(html)
    assert (f.stars, f.amenities, f.rooms) == (3.0, frozenset({"завтрак"}), ("номер deluxe sea-view",))
