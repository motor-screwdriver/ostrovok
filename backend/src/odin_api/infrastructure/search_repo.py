"""Хранилище поиска: каталог, районы, кандидаты со значениями признаков, лог запросов."""

from datetime import timedelta
from typing import Any

from odin_common.clock import Clock, SystemClock
from odin_common.db.geo_tables import districts
from odin_common.db.service_tables import search_log
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import features, hotels, observations, units
from sqlalchemy import ColumnElement, exists, func, literal, or_, select
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.domain.districts import with_aliases
from odin_api.domain.models import Candidate, District, UnitValue
from odin_api.domain.rooms import split_rooms
from odin_api.infrastructure.common import listed, uuids
from odin_api.infrastructure.knowledge import snapshot, supporting
from odin_api.infrastructure.research import research_states


def location_filter(location: str) -> ColumnElement[bool]:
    """Отель в районе: по district_code (в т.ч. кварталам района) или геометрически."""
    children = select(districts.c.code).where(districts.c.parent_code == location)
    inside = exists(
        select(literal(1)).where(districts.c.code == location, func.ST_Within(hotels.c.geom, districts.c.geom))
    )
    return or_(hotels.c.district_code == location, hotels.c.district_code.in_(children), inside)


class SearchRepo:
    def __init__(self, engine: AsyncEngine, clock: Clock | None = None) -> None:
        self.engine = engine
        self.clock = clock or SystemClock()

    async def feature_specs(self) -> list[tuple[str, dict[str, Any]]]:
        async with self.engine.connect() as conn:
            rows = (await conn.execute(select(features.c.code, features.c.spec).order_by(features.c.code))).all()
        return [(r.code, r.spec) for r in rows]

    async def districts(self) -> list[District]:
        async with self.engine.connect() as conn:
            rows = (await conn.execute(select(districts.c.code, districts.c.name).order_by(districts.c.code))).all()
        return with_aliases([District(r.code, r.name) for r in rows])

    async def hotel_names(self) -> list[tuple[str, str]]:
        """Названия всех показываемых отелей: запрос по названию («W Barcelona») — не по признакам."""
        rows = await self._rows(select(hotels.c.id, hotels.c.name).where(listed()).order_by(hotels.c.name))
        return [(str(r.id), r.name) for r in rows]

    async def candidates(
        self, codes: list[str], location: str | None, *, hotel_ids: list[str] | None = None
    ) -> list[Candidate]:
        where = [listed(), *([location_filter(location)] if location else [])]
        if hotel_ids is not None:
            where.append(hotels.c.id.in_(uuids(hotel_ids[:50])))
        hotel_rows = await self._rows(select(hotels.c.id, hotels.c.name).where(*where))
        by_hotel: dict[str, list[UnitValue]] = {str(r.id): [] for r in hotel_rows}
        if codes and by_hotel:
            stmt = (
                select(
                    units.c.hotel_id,
                    units.c.id,
                    units.c.level,
                    units.c.label,
                    units.c.facade_side,
                    units.c.floor_from,
                    units.c.floor_to,
                    fv,
                    features.c.spec,
                    features.c.version.label("spec_version"),
                    features.c.updated_at.label("spec_updated_at"),
                )
                .join(fv, fv.c.unit_id == units.c.id)
                .join(hotels, hotels.c.id == units.c.hotel_id)
                .join(features, features.c.code == fv.c.feature_code)
                .where(fv.c.feature_code.in_(codes), *where)
            )
            async with self.engine.connect() as conn:
                rows = list((await conn.execute(stmt)).all())
                obs = await supporting(conn, rows)
            for r in rows:
                by_hotel[str(r.hotel_id)].append(_unit_value(r, snapshot(r, obs, self.clock.now())))
        return [Candidate(str(r.id), r.name, *map(tuple, split_rooms(by_hotel[str(r.id)]))) for r in hotel_rows]

    async def observation_sources(self, ids: list[str]) -> dict[str, str]:
        if not ids:
            return {}
        stmt = select(observations.c.id, observations.c.source).where(observations.c.id.in_(uuids(ids)))
        return {str(r.id): r.source for r in await self._rows(stmt)}

    async def research_states(self, hotel_ids: list[str], codes: list[str]) -> dict[str, dict[str, Any]]:
        return await research_states(self.engine, hotel_ids, codes)

    async def saved_search(self, query_id: str) -> dict[str, Any] | None:
        rows = await self._rows(
            select(search_log).where(
                search_log.c.id == uuids([query_id])[0],
                search_log.c.created_at > self.clock.now() - timedelta(minutes=10),
            )
        )
        return dict(rows[0]._mapping) if rows else None

    async def log_search(
        self, query: str, parsed: dict[str, Any], unmapped: list[str], count: int, latency_ms: float
    ) -> str:
        stmt = (
            search_log.insert()
            .values(query=query, parsed=parsed, unmapped=unmapped, result_count=count, latency_ms=latency_ms)
            .returning(search_log.c.id)
        )
        async with self.engine.begin() as conn:
            return str((await conn.execute(stmt)).scalar_one())

    async def _rows(self, stmt: Any) -> list[Any]:
        async with self.engine.connect() as conn:
            return list((await conn.execute(stmt)).all())


def _unit_value(r: Any, safe: dict[str, Any]) -> UnitValue:
    return UnitValue(
        unit_id=str(r.id),
        level=r.level,
        label=r.label,
        feature_code=r.feature_code,
        value=safe["value"],
        details=safe["details"],
        confidence=safe["confidence"],
        status=safe["status"],
        observation_ids=tuple(safe["observation_ids"]),
        facade_side=r.facade_side,
        floor_from=r.floor_from,
        floor_to=r.floor_to,
    )
