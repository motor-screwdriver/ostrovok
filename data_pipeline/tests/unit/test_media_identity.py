import pytest

from odin_data.domain.media_match import Photo, score


@pytest.mark.parametrize(
    "title",
    [
        "Hotel Claris, c. Pau Claris 150 (Barcelona)",
        "Amrey Saint Pau Hotel Barcelona",
        "Barcelona, Hopital de la santa creu i de Sant Pau",
    ],
)
def test_la_pau_does_not_match_other_pau_landmarks(title):
    photo = Photo("u", None, title, None, None, via="openverse", categories=("hotel", "barcelona"))
    assert score(photo, "Hotel Boutique La Pau", 41.37, 2.17) == 0


def test_la_pau_matches_its_own_name():
    photo = Photo("u", None, "Hotel La Pau Barcelona", None, None, via="openverse")
    assert score(photo, "Hotel Boutique La Pau", 41.37, 2.17) > 0
