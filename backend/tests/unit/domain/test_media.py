from odin_api.domain.media import media_url


def test_wikimedia_urls_become_proxy_paths_without_tracking_query() -> None:
    thumb = "https://thumb.wikimedia.org/wikipedia/commons/thumb/6/6a/A_%2893%29.jpg/330px-A_%2893%29.jpg?utm_source=x"
    assert media_url(thumb) == "/media/thumb/wikipedia/commons/thumb/6/6a/A_%2893%29.jpg/330px-A_%2893%29.jpg"
    assert media_url("https://upload.wikimedia.org/wikipedia/commons/6/6a/A.jpg?utm=1") == (
        "/media/upload/wikipedia/commons/6/6a/A.jpg"
    )


def test_other_hosts_and_empty_values_pass_through() -> None:
    assert media_url("https://hotel.example/p.jpg") == "https://hotel.example/p.jpg"
    assert media_url("http://upload.wikimedia.org/x.jpg") == "http://upload.wikimedia.org/x.jpg"
    assert media_url(None) is None
    assert media_url("") == ""
