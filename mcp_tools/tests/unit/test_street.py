"""Проезд к входу: адрес → улица, теги доступа, группа сегментов одной улицы."""

import pytest

from odin_mcp.domain import street as st


def seg(name, highway, d, **tags):
    return st.to_street(name, {"highway": highway, **tags}, d)


@pytest.mark.parametrize(
    ("address", "words"),
    [
        ("C Jaume I 11", {"jaume", "i"}),
        ("Pg Joan Borbo C Barcelona 54", {"joan", "borbo", "barcelona"}),
        ("Carrer de la Marina 19 - 21", {"marina"}),
        (None, set()),
    ],
)
def test_address_street_words(address, words):
    assert st.address_street(address) == words


@pytest.mark.parametrize(
    ("tags", "expected"),
    [
        ({"highway": "residential"}, True),
        ({"highway": "pedestrian"}, False),
        ({"highway": "residential", "motor_vehicle": "private"}, False),
        ({"highway": "service", "access": "no", "motor_vehicle": "destination"}, True),  # специфичный тег главнее
        ({"highway": "primary_link", "access": "no"}, False),
        ({"highway": "footway"}, False),
    ],
)
def test_is_drivable(tags, expected):
    assert st.is_drivable(tags) is expected


def test_parking_aisle_is_not_an_entrance_street():
    assert seg("Passeig", "service", 5, service="parking_aisle") is None


def test_pedestrian_street_from_address_beats_nearer_road():
    streets = [seg("Carrer de la Lleona", "pedestrian", 1.0), seg("Carrer d'Avinyó", "residential", 18.0)]

    a = st.decide_access(streets, "C Lleona 12")

    assert a and a.car_access is False and a.matched_by == "address"


def test_sibling_lane_of_same_street_makes_it_drivable():
    streets = [
        seg("La Rambla", "living_street", 5, motor_vehicle="private"),
        seg("La Rambla", "living_street", 28, motor_vehicle="destination"),
    ]

    assert st.decide_access(streets, "C Rambla 19").car_access is True


def test_parenthesized_suffix_does_not_split_street():
    streets = [seg("Gran Via (lateral mar)", "residential", 20.0), seg("Gran Via", "primary_link", 12.0, access="no")]

    assert st.decide_access(streets, "Gran Via 322").car_access is True


def test_no_address_match_uses_only_close_named_street():
    near = [seg(None, "service", 5.0), seg("Carrer X", "residential", 12.0)]

    assert st.decide_access(near, "Pl Zzz 1").matched_by == "nearest"
    assert st.decide_access([seg("Carrer X", "residential", 45.0)], None) is None
    assert st.decide_access([], "C Y 1") is None
