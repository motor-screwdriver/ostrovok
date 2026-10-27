import httpx
import pytest

from odin_api.application.errors import NotFound
from odin_api.application.media import MediaService
from odin_api.infrastructure.site_photos import SitePhotoProxy

PHOTO = "https://hotel.example/img/facade.jpg"


class Proxy(SitePhotoProxy):
    """Без БД: «записанные в hotel_media» адреса задаются списком."""

    def __init__(self, handler, listed=(PHOTO,)):
        super().__init__(engine=None, client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))  # type: ignore[arg-type]
        self.listed = set(listed)
        self.calls = 0

    async def known(self, url: str) -> bool:
        return url in self.listed

    async def fetch(self, url: str):
        self.calls += 1
        return await super().fetch(url)


def image(_request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, content=b"\xff\xd8jpeg", headers={"content-type": "image/jpeg; charset=binary"})


async def test_listed_photo_is_fetched_with_its_type():
    assert await Proxy(image).fetch(PHOTO) == (b"\xff\xd8jpeg", "image/jpeg")


@pytest.mark.parametrize("url", ["https://evil.example/x.jpg", "file:///etc/passwd", "http://169.254.169.254/"])
async def test_unlisted_or_non_http_url_is_never_downloaded(url):
    hits = []
    proxy = Proxy(lambda r: hits.append(r) or image(r))

    assert await proxy.fetch(url) is None and hits == []


@pytest.mark.parametrize(
    "response",
    [httpx.Response(200, text="<html>", headers={"content-type": "text/html"}), httpx.Response(404)],
)
async def test_non_image_or_error_response_is_rejected(response):
    assert await Proxy(lambda r: response).fetch(PHOTO) is None


async def test_service_turns_missing_photo_into_not_found():
    service = MediaService(Proxy(image, listed=()))

    with pytest.raises(NotFound):
        await service.site_photo(PHOTO)
