"""Фото с официальных сайтов отелей через свой прокси: только адреса, которые пайплайн записал в hotel_media."""

from odin_api.application.errors import NotFound
from odin_api.application.ports import SitePhotos


class MediaService:
    def __init__(self, photos: SitePhotos) -> None:
        self.photos = photos

    async def site_photo(self, url: str) -> tuple[bytes, str]:
        found = await self.photos.fetch(url)
        if found is None:
            raise NotFound("Фото не найдено", {"url": url[:200]})
        return found
