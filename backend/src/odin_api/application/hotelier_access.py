"""Вход отельера по ссылке с токеном: HMAC-SHA256 от id отеля на секрете HOTELIER_TOKEN_SECRET.

Секрет не задан — кабинет открыт, как раньше (демо); задан — запрос к отелю или его вопросу несёт X-Hotelier-Token.
# ponytail: токен бессрочный, один на отель; отзыв — смена секрета (все ссылки сразу). Апгрейд — таблица токенов со
# сроком и отзывом по одному.
"""

import base64
import hashlib
import hmac

from odin_api.application.errors import Forbidden


class HotelierAccess:
    def __init__(self, secret: str | None) -> None:
        self._key = secret.encode() if secret else None

    @property
    def enabled(self) -> bool:
        return self._key is not None

    def token(self, hotel_id: str) -> str:
        if self._key is None:
            raise ValueError("HOTELIER_TOKEN_SECRET не задан: ссылки отельеров не нужны")
        mac = hmac.new(self._key, hotel_id.lower().encode(), hashlib.sha256).digest()
        return base64.urlsafe_b64encode(mac[:18]).decode()

    def check(self, hotel_id: str, token: str | None) -> None:
        if self._key is None:
            return
        if not token or not hmac.compare_digest(self.token(hotel_id), token):
            raise Forbidden(
                "Откройте кабинет по ссылке отельера: она не подходит к этому отелю", {"hotel_id": hotel_id}
            )

    def link(self, base_url: str, hotel_id: str) -> str:
        return f"{base_url.rstrip('/')}/#/hotelier?hotel={hotel_id}&token={self.token(hotel_id)}"
