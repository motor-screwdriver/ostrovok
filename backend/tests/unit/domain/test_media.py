from odin_api.domain.media import media_url


def test_wikimedia_urls_become_proxy_paths_without_tracking_query() -> None:
    thumb = "https://thumb.wikimedia.org/wikipedia/commons/thumb/6/6a/A_%2893%29.jpg/330px-A_%2893%29.jpg?utm_source=x"
    assert media_url(thumb) == "/media/thumb/wikipedia/commons/thumb/6/6a/A_%2893%29.jpg/330px-A_%2893%29.jpg"
    assert media_url("https://upload.wikimedia.org/wikipedia/commons/6/6a/A.jpg?utm=1") == (
        "/media/upload/wikipedia/commons/6/6a/A.jpg"
    )


def test_other_hosts_and_empty_values_pass_through() -> None:
    assert media_url("https://hotel.example/p.jpg") == "https://hotel.example/p.jpg"
    assert media_url("https://live.staticflickr.com/1/a_b.jpg", "openverse") == (
        "/media/site?u=https%3A%2F%2Flive.staticflickr.com%2F1%2Fa_b.jpg"
    )
    assert media_url("http://upload.wikimedia.org/x.jpg") == "http://upload.wikimedia.org/x.jpg"
    assert media_url(None) is None
    assert media_url("") == ""


def test_hotel_site_photos_go_through_allowlisted_site_proxy() -> None:
    url = "https://hotel.example/p.jpg?w=1&h=2"

    assert media_url(url, "hotel_website") == "/media/site?u=https%3A%2F%2Fhotel.example%2Fp.jpg%3Fw%3D1%26h%3D2"


def test_ostrovok_photos_use_same_origin_proxy() -> None:
    assert media_url("https://cdn.example/hotel.jpg", "ostrovok") == (
        "/media/site?u=https%3A%2F%2Fcdn.example%2Fhotel.jpg"
    )
