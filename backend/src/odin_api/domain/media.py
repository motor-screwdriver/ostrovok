"""Ссылки на медиа: фото Wikimedia отдаём через свой кэширующий прокси `/media/...` (nginx web).

Клиенты получают относительный путь и разрешают его от адреса API: один хост, HTTP/2, кэш на нашем сервере
(первый запрос идёт в Wikimedia, остальные — с диска), а не сторонний домен с его задержками и лимитами.
"""

from urllib.parse import urlsplit

PROXIED = {"thumb.wikimedia.org": "/media/thumb", "upload.wikimedia.org": "/media/upload"}


def media_url(url: str | None) -> str | None:
    """https://thumb.wikimedia.org/a/b.jpg?utm=… → /media/thumb/a/b.jpg; чужие хосты — как есть."""
    if not url:
        return url
    parts = urlsplit(url)
    prefix = PROXIED.get(parts.netloc) if parts.scheme == "https" else None
    return f"{prefix}{parts.path}" if prefix else url
