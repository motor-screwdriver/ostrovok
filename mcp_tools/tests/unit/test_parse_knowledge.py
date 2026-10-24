import pytest

from odin_mcp.domain import parse_knowledge as pk


def test_wikidata_dedups_items_and_converts_km_to_m():
    b = {
        "item": {"value": "http://www.wikidata.org/entity/Q42"},
        "itemLabel": {"value": "Casa"},
        "dist": {"value": "0.045"},
        "styleLabel": {"value": "Modernisme"},
        "inception": {"value": "1905-01-01T00:00:00Z"},
    }

    items = pk.parse_wikidata({"results": {"bindings": [b, b, {"item": {"value": "x/not-qid"}}]}})

    assert items == [
        {"qid": "Q42", "label": "Casa", "architect": None, "style": "Modernisme", "year": 1905, "distance_m": 45}
    ]


@pytest.mark.parametrize("data", [None, {}, {"results": {}}])
def test_wikidata_unexpected_schema_raises(data):
    with pytest.raises(ValueError):
        pk.parse_wikidata(data)


def test_commons_builds_urls_and_respects_limit():
    data = {
        "query": {"geosearch": [{"title": "File:La Pedrera.jpg", "dist": 12.4}, {"title": "File:B.jpg", "dist": 30}]}
    }

    photos = pk.parse_commons(data, limit=1)

    assert (
        len(photos) == 1
        and photos[0]["url"].endswith("Special:FilePath/La_Pedrera.jpg?width=800")
        and photos[0]["distance_m"] == 12
    )


def test_commons_missing_geosearch_raises():
    with pytest.raises(ValueError):
        pk.parse_commons({"error": {"code": "x"}}, 5)


def test_gbfs_distances_sorted_and_incomplete_stations_skipped():
    data = {
        "data": {"stations": [{"lat": 41.40, "lon": 2.17}, {"lat": 41.391, "lon": 2.17}, {"name": "без координат"}]}
    }

    d = pk.parse_gbfs_stations(data, 41.39, 2.17)

    assert len(d) == 2 and d[0] == pytest.approx(111, abs=2) and d == sorted(d)


def test_cells_counts_radio_types():
    assert pk.parse_cells({"cells": [{"radio": "lte"}, {"radio": "LTE"}, {"radio": "GSM"}, {"radio": "NR"}]}) == {
        "lte": 2,
        "nr": 1,
    }
    with pytest.raises(ValueError):
        pk.parse_cells({"error": "key"})


def test_html_to_text_drops_scripts_collapses_whitespace_and_keeps_paragraphs():
    html = (
        "<html><head><style>p{}</style><script>var x = '<p>no</p>'</script></head>"
        "<body><h1> Hotel&nbsp;Mar </h1><p>Pets   OK</p><br><p>Wi-Fi &amp; pool</p></body></html>"
    )

    assert pk.html_to_text(html) == "Hotel Mar\nPets OK\nWi-Fi & pool"


def test_html_to_text_is_capped_and_survives_broken_markup():
    assert len(pk.html_to_text("<p>" + "слово " * 10000)) <= pk.MAX_TEXT_CHARS
    assert pk.html_to_text("<div><p>unclosed <b>bold") == "unclosed bold"


@pytest.mark.parametrize(
    ("robots", "url", "allowed"),
    [
        (None, "https://h.test/", True),  # robots.txt нет
        ("User-agent: *\nDisallow: /", "https://h.test/", False),
        ("User-agent: *\nDisallow: /admin", "https://h.test/", True),
        ("User-agent: odin-mcp\nDisallow: /\n\nUser-agent: *\nAllow: /", "https://h.test/", False),
        ("", "https://h.test/", True),
    ],
)
def test_robots_allows(robots, url, allowed):
    assert pk.robots_allows(robots, url) is allowed
