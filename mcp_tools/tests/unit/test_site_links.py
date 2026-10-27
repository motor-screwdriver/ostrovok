"""Навигация ограничена сайтом отеля; исходный путь website не теряется."""

import pytest

from odin_mcp.application.hotel_site import chain_homepage, redirected_home, target
from odin_mcp.domain.model import ToolFailure
from odin_mcp.domain.site_links import site_links


def test_links_include_same_site_pages_and_drop_other_origins():
    html = '<a href="/faq">FAQ</a><a href="services">Services</a><a href="https://evil.test/a">No</a>'
    html += '<a href="//evil.test/">No</a><a href="mailto:a@hotel.test">No</a><a href="/faq">Again</a>'
    assert site_links(html, "https://hotel.test/en/") == ["/faq", "/en/services"]


def test_brand_hotel_path_is_preserved_by_default():
    assert target("https://chain.test/hotels/barcelona/hotel-a", None) == (
        "https://chain.test/",
        "https://chain.test/hotels/barcelona/hotel-a",
    )
    assert target("hotel.test", "/faq") == ("https://hotel.test/", "https://hotel.test/faq")


@pytest.mark.parametrize("path", ["https://evil.test/", "//evil.test/", "faq", "file:///etc/passwd"])
def test_absolute_or_non_site_paths_are_rejected(path):
    with pytest.raises(ToolFailure, match="path"):
        target("https://hotel.test", path)


@pytest.mark.parametrize(
    ("website", "shared", "chain"),
    [
        ("https://www.nh-hotels.com", 7, True),
        ("https://www.cataloniahotels.com/es/", 10, True),
        ("https://www.cataloniahotels.com/es/hotel/catalonia-atenas", 10, False),  # страница самого отеля
        ("https://hotelmiramarbarcelona.com/", 1, False),  # свой сайт отеля
        (None, 3, False),
    ],
)
def test_chain_homepage_only_for_shared_domain_root(website, shared, chain):
    assert chain_homepage(website, shared) is chain


@pytest.mark.parametrize(
    ("requested", "final", "home"),
    [
        (
            "http://www.hoteles-catalonia.com/es/hoteles/park-guell/index.jsp",
            "https://www.cataloniahotels.com/es",
            True,
        ),
        ("https://hotel.test/en/rooms", "https://hotel.test/en/rooms/", False),
        ("https://hotel.test/", "https://hotel.test/es/", False),  # просили главную своего сайта — это не подмена
    ],
)
def test_redirect_from_hotel_page_to_homepage_is_detected(requested, final, home):
    assert redirected_home(requested, final) is home
