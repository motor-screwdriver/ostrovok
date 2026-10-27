"""Стороны здания и номера на них для формы отельера; постановка задачи rooms_form."""

from typing import Any
from uuid import UUID

from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import hotels, units
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.infrastructure.common import enqueue

Json = dict[str, Any]


class RoomsRepo:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def hotel_exists(self, hotel_id: str) -> bool:
        async with self.engine.connect() as conn:
            return (await conn.execute(select(hotels.c.id).where(hotels.c.id == UUID(hotel_id)))).first() is not None

    async def room_sides(self, hotel_id: str) -> list[Json]:
        """Фасады по азимуту: подпись, ответ rooms_facing (если есть) и сколько юнитов-номеров уже создано."""
        rooms = units.alias("rooms")
        count = (
            select(func.count())
            .where(
                rooms.c.hotel_id == units.c.hotel_id,
                rooms.c.level == "room",
                rooms.c.facade_side == units.c.facade_side,
            )
            .scalar_subquery()
        )
        stmt = (
            select(units.c.id, units.c.facade_side, units.c.label, units.c.azimuth_deg, fv.c.value, count.label("n"))
            .outerjoin(fv, and_(fv.c.unit_id == units.c.id, fv.c.feature_code == "rooms_facing"))
            .where(units.c.hotel_id == UUID(hotel_id), units.c.level == "facade", units.c.facade_side.is_not(None))
            .order_by(units.c.azimuth_deg.nulls_last(), units.c.facade_side)
        )
        async with self.engine.connect() as conn:
            rows = (await conn.execute(stmt)).all()
        return [_side(r) for r in rows]

    async def enqueue_rooms(self, payload: Json, key: str) -> int:
        async with self.engine.begin() as conn:
            return await enqueue(conn, "rooms_form", payload, key, 10)


def _side(r: Any) -> Json:
    rooms = r.value if isinstance(r.value, str) else None
    return {
        "unit_id": str(r.id),
        "facade_side": r.facade_side,
        "label": r.label,
        "azimuth_deg": r.azimuth_deg,
        "rooms": rooms,
        "rooms_count": int(r.n),
    }
