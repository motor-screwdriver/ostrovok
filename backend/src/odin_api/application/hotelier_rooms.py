"""Форма «номера по сторонам» в кабинете отельера: какие номера на какую сторону здания выходят.

Отправка ставит задачу воркеру `rooms_form` (contracts/events.md): наблюдение отельера rooms_facing на каждую сторону,
юниты-номера и наследование значений фасада. Доступ — как у остального кабинета (HotelierAccess, X-Hotelier-Token).
"""

import hashlib
import json
from typing import Any

from odin_api.application.errors import InvalidInput, NotFound
from odin_api.application.hotelier_access import HotelierAccess
from odin_api.application.ports import Json, RoomsStore
from odin_api.domain.rooms import parse_room_ranges

BAD_RANGES = "номера: диапазоны вида «501–510, 601» (до 300 на сторону)"


class HotelierRooms:
    def __init__(self, store: RoomsStore, access: HotelierAccess) -> None:
        self.store, self.access = store, access

    async def get(self, hotel_id: str, token: str | None) -> Json:
        self.access.check(hotel_id, token)
        if not await self.store.hotel_exists(hotel_id):
            raise NotFound("Отель не найден", {"hotel_id": hotel_id})
        return {"hotel_id": hotel_id, "sides": await self.store.room_sides(hotel_id)}

    async def submit(self, hotel_id: str, sides: list[dict[str, Any]], token: str | None) -> Json:
        current = await self.get(hotel_id, token)
        known = {s["facade_side"] for s in current["sides"]}
        filled = [s for s in sides if str(s.get("rooms") or "").strip()]
        bad = [s["facade_side"] for s in filled if s["facade_side"] not in known or not parse_room_ranges(s["rooms"])]
        if bad or not filled:
            raise InvalidInput(BAD_RANGES if bad else "заполните хотя бы одну сторону", {"sides": bad})
        clean = [{"facade_side": s["facade_side"], "rooms": parse_room_ranges(s["rooms"])} for s in filled]
        payload = {"hotel_id": hotel_id, "sides": clean}
        digest = hashlib.sha1(json.dumps(payload["sides"], ensure_ascii=False).encode()).hexdigest()[:16]
        return {"status": "accepted", "job_id": await self.store.enqueue_rooms(payload, f"rooms:{hotel_id}:{digest}")}
