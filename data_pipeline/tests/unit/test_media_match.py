from dataclasses import replace

from odin_data.domain.media_match import Photo, distance_m, nearest, pick, score

LAT, LON = 41.386, 2.1948


def photo(title: str, *, via: str = "geo", lat: float | None = LAT, lon: float | None = LON, cats: tuple[str, ...] = (),
          description: str = "") -> Photo:  # fmt: skip
    return Photo(f"https://x/{title}.jpg", None, f"File:{title}.jpg", "CC BY", "a", lat, lon, cats, description, via)


def test_nearby_photo_of_another_building_is_rejected() -> None:
    other = photo("German Consulate in Barcelona - Torre Mapfre 02", cats=("German Consulate, Barcelona",))

    assert score(other, "Hotel Sofitel Barcelona Skipper", LAT, LON) == 0.0
    assert pick([other], "Hotel Sofitel Barcelona Skipper", LAT, LON) == []


def test_photo_named_after_hotel_near_the_point_is_accepted() -> None:
    p = photo("Hotel SB Icaria Barcelona", lat=LAT + 0.0003)

    assert pick([p], "Hotel SB Icària Barcelona", LAT, LON) == [p]


def test_category_named_after_hotel_wins_even_without_coordinates() -> None:
    p = photo("Building 3", lat=None, lon=None, cats=("Hotel Arts Barcelona",))

    assert score(p, "Hotel Arts Barcelona", LAT, LON) == 3.0


def test_wikidata_image_is_trusted_when_nearby_or_named() -> None:
    assert score(photo("Anything", via="wikidata"), "Hotel W Barcelona", LAT, LON) == 3.0
    assert score(photo("Hotel W Barcelona", via="wikidata", lat=None, lon=None), "Hotel W Barcelona", LAT, LON) == 3.0


def test_wikidata_image_of_another_object_is_rejected() -> None:
    wrong = photo("Expo Hotel Barcelona", via="wikidata", lat=None, lon=None)  # Moxy -> Expo Hotel

    assert score(wrong, "Hotel Moxy Barcelona", LAT, LON) == 0.0


def test_namesake_category_from_another_city_is_rejected() -> None:
    sd = photo("Manchester Grand Hyatt Hotel, San Diego", lat=None, lon=None, cats=("Grand Hyatt hotels",))

    assert score(sd, "Hotel Grand Hyatt Barcelona", LAT, LON) == 0.0


def test_neighbour_mentioned_only_in_description_is_rejected() -> None:
    p = photo("Hotel Barcelona Center", description="Carrer de Balmes 117")

    assert score(p, "Hotel Balmes", LAT, LON) == 0.0


def test_single_word_name_needs_the_word_hotel() -> None:
    assert score(photo("Colors of the street"), "Hotel Colors", LAT, LON) == 0.0
    assert score(photo("Hotel Colors entrance"), "Hotel Colors", LAT, LON) >= 2.0


def test_name_match_far_away_is_rejected() -> None:
    far = photo("Hotel Rialto", lat=LAT + 0.01)  # ~1.1 км

    assert score(far, "Hotel Rialto", LAT, LON) == 0.0


def test_untagged_file_needs_full_name_hotel_word_and_barcelona_in_title() -> None:
    ok = photo("Hotel Silken Concordia, Barcelona", lat=None, lon=None)
    bad = photo("Concordia 2019", lat=None, lon=None, description="hotel silken")

    assert score(ok, "Hotel Silken Concordia", LAT, LON) == 1.5
    assert score(bad, "Hotel Silken Concordia", LAT, LON) == 0.0


def test_pick_keeps_best_first_dedups_and_limits() -> None:
    a = photo("Hotel Claris 1")
    b = photo("Hotel Claris 2", via="wikidata")

    got = pick([a, a, b], "Hotel Claris", LAT, LON, limit=2)

    assert got == [b, a]


def test_distance_is_none_without_coordinates() -> None:
    assert distance_m(photo("x", lat=None, lon=None), LAT, LON) is None


def test_nearest_fallback_keeps_geotagged_thumbs_by_distance() -> None:
    far = replace(photo("Street far", lat=LAT + 0.002), thumb_url="t1")
    near = replace(photo("Street near", lat=LAT + 0.0005), thumb_url="t2")
    no_thumb, video = photo("No thumb"), replace(photo("Clip"), url="https://x/clip.webm", thumb_url="t3")

    portrait = replace(photo("Maria Josep Estanyol1", lat=LAT + 0.0001), thumb_url="t4", categories=("Portraits",))

    assert nearest([far, no_thumb, video, near, near, portrait], LAT, LON) == [near, far]
