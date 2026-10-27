"""Ссылки на медиа: фото Wikimedia отдаём через свой кэширующий прокси `/media/...` (nginx web).

Клиенты получают относительный путь и разрешают его от адреса API: один хост, HTTP/2, кэш на нашем сервере
(первый запрос идёт в Wikimedia, остальные — с диска), а не сторонний домен с его задержками и лимитами.
Фото с официальных сайтов отелей (source=hotel_website) идут через `/media/site?u=…`: их хосты не отдают CORS, без
прокси Flutter web их не нарисует. Прокси отдаёт только адреса из hotel_media этого источника — не открытый прокси.
"""

from urllib.parse import quote, urlsplit

PROXIED = {"thumb.wikimedia.org": "/media/thumb", "upload.wikimedia.org": "/media/upload"}
SITE_SOURCE = "hotel_website"
NEARBY_SOURCE = "wikimedia_nearby"  # ближайшие геофото улицы — не сам отель
SITE_PROXY = "/media/site?u="


def media_url(url: str | None, source: str | None = None) -> str | None:
    """https://thumb.wikimedia.org/a/b.jpg?utm=… → /media/thumb/a/b.jpg; сайт отеля → /media/site; прочее как есть."""
    if not url:
        return url
    parts = urlsplit(url)
    prefix = PROXIED.get(parts.netloc) if parts.scheme == "https" else None
    if prefix:
        return f"{prefix}{parts.path}"
    if source == SITE_SOURCE and parts.scheme in {"http", "https"}:
        return SITE_PROXY + quote(url, safe="")
    return url
