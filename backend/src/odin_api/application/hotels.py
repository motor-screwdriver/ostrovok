"""Отели: список, карточка, наблюдения, сравнение 2–3 отелей, районы."""

import re
from uuid import UUID

from odin_api.application.errors import InvalidInput, NotFound
from odin_api.application.ports import HotelStore, Json
from odin_api.domain.compare import CellIn, compare_rows
from odin_api.domain.room_request import room_request

CODE = re.compile(r"^[a-z][a-z0-9_]{2,47}$")
MAX_OFFSET = 10**9


class HotelService:
    def __init__(self, store: HotelStore) -> None:
        self.store = store

    async def list_hotels(self, limit: int, offset: int) -> list[Json]:
        return await self.store.list_hotels(limit, min(offset, MAX_OFFSET))

    async def detail(self, hotel_id: str) -> Json:
        found = await self.store.detail(hotel_id)
        if found is None:
            raise NotFound("Отель не найден", {"hotel_id": hotel_id})
        return found

    async def observations(
        self, hotel_id: str, feature_code: str | None, limit: int = 500, offset: int = 0
    ) -> list[Json]:
        code = feature_code or None  # пустой фильтр = без фильтра
        if code is not None and not CODE.match(code):
            code = ""  # такого кода в каталоге быть не может: отель проверим, наблюдений не будет
        found = await self.store.observations(hotel_id, code, limit, min(offset, MAX_OFFSET))
        if found is None:
            raise NotFound("Отель не найден", {"hotel_id": hotel_id})
        return found

    async def room_request(self, hotel_id: str, codes: str | None) -> Json:
        """Какой номер просить на ресепшене: сторона и этаж под пожелания (codes через запятую; пусто — все)."""
        wanted = [c for c in dict.fromkeys((codes or "").replace(" ", "").split(",")) if c]
        if len(wanted) > 10 or not all(CODE.match(c) for c in wanted):
            raise InvalidInput("codes: до 10 кодов признаков через запятую")
        found = await self.detail(hotel_id)
        return room_request(found["units"], found["features"], wanted)

    async def locations(self) -> list[Json]:
        return await self.store.locations()

    async def compare(self, ids: str) -> Json:
        hotel_ids = _parse_ids(ids)
        summaries = await self.store.summaries(hotel_ids)
        missing = [h for h in hotel_ids if h not in summaries]
        if missing:
            raise NotFound("Отель не найден", {"hotel_ids": missing})
        views = await self.store.feature_views(hotel_ids)
        cells = [
            CellIn(
                hotel_id=v["hotel_id"],
                feature_code=v["feature_code"],
                title=v["title"],
                value_unit=v.get("value_unit"),
                value=v.get("value"),
                details=v.get("details") or {},
                status=v["status"],
                confidence=v["confidence"],
                unit_label=v.get("unit_label"),
                higher_is_better=v.get("higher_is_better"),
            )
            for v in views
        ]
        return {"hotels": [summaries[h] for h in hotel_ids], "rows": compare_rows(hotel_ids, cells)}


def _parse_ids(raw: str) -> list[str]:
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    try:
        ids = [str(UUID(p)) for p in parts]
    except ValueError as exc:
        raise InvalidInput("ids: нужны id отелей (uuid) через запятую") from exc
    ids = list(dict.fromkeys(ids))
    if not 2 <= len(ids) <= 3:
        raise InvalidInput("Для сравнения нужно 2–3 разных отеля", {"count": len(ids)})
    return ids
