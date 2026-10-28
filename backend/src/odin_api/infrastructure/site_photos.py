"""Прокси фото сайтов отелей, Островка и Openverse. Адрес обязан быть в hotel_media, иначе None.

Не открытый прокси: произвольный URL не скачивается. Отдаём только image/* не больше MAX_BYTES; nginx кэширует ответ.
"""

import httpx
from odin_common.db.tables import hotel_media
from sqlalchemy import exists, or_, select
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.domain.media import SITE_SOURCES

MAX_BYTES = 8 * 1024 * 1024
UA = {"User-Agent": "OdinStepHackathonBot/0.1 (hackathon prototype; https://github.com/motor-screwdriver/ostrovok)"}


class SitePhotoProxy:
    def __init__(self, engine: AsyncEngine, client: httpx.AsyncClient | None = None) -> None:
        self.engine = engine
        self.client = client or httpx.AsyncClient(timeout=10.0, follow_redirects=True, headers=UA)

    async def known(self, url: str) -> bool:
        listed = or_(hotel_media.c.url == url, hotel_media.c.thumb_url == url)
        async with self.engine.connect() as conn:
            query = select(exists().where(hotel_media.c.source.in_(SITE_SOURCES), listed))
            return bool((await conn.execute(query)).scalar())

    async def fetch(self, url: str) -> tuple[bytes, str] | None:
        if not url.startswith(("http://", "https://")) or not await self.known(url):
            return None
        try:
            resp = await self.client.get(url)
        except httpx.HTTPError:
            return None
        kind = resp.headers.get("content-type", "").split(";")[0].strip().lower()
        if resp.status_code != 200 or not kind.startswith("image/") or len(resp.content) > MAX_BYTES:
            return None
        return resp.content, kind
