"""Хранилище поиска: каталог, районы, кандидаты со значениями признаков, лог запросов."""

from typing import Any

from odin_common.db.geo_tables import districts
from odin_common.db.service_tables import search_log
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import features, hotels, observations, units
from sqlalchemy import ColumnElement, exists, func, literal, or_, select
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_api.domain.districts import with_aliases
from odin_api.domain.models import Candidate, District, UnitValue
from odin_api.infrastructure.common import listed, uuids


def location_filter(location: str) -> ColumnElement[bool]:
    """Отель в районе: по district_code (в т.ч. кварталам района) или геометрически."""
    children = select(districts.c.code).where(districts.c.parent_code == location)
    inside = exists(
        select(literal(1)).where(districts.c.code == location, func.ST_Within(hotels.c.geom, districts.c.geom))
    )
    return or_(hotels.c.district_code == location, hotels.c.district_code.in_(children), inside)


class SearchRepo:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def feature_specs(self) -> list[tuple[str, dict[str, Any]]]:
        async with self.engine.connect() as conn:
            rows = (await conn.execute(select(features.c.code, features.c.spec).order_by(features.c.code))).all()
        return [(r.code, r.spec) for r in rows]

    async def districts(self) -> list[District]:
        async with self.engine.connect() as conn:
            rows = (await conn.execute(select(districts.c.code, districts.c.name).order_by(districts.c.code))).all()
        return with_aliases([District(r.code, r.name) for r in rows])

    async def candidates(self, codes: list[str], location: str | None) -> list[Candidate]:
        where = [listed(), *([location_filter(location)] if location else [])]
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
                )
                .join(fv, fv.c.unit_id == units.c.id)
                .join(hotels, hotels.c.id == units.c.hotel_id)
                .where(fv.c.feature_code.in_(codes), *where)
            )
            for r in await self._rows(stmt):
                by_hotel[str(r.hotel_id)].append(_unit_value(r))
        return [Candidate(str(r.id), r.name, tuple(by_hotel[str(r.id)])) for r in hotel_rows]

    async def observation_sources(self, ids: list[str]) -> dict[str, str]:
        if not ids:
            return {}
        stmt = select(observations.c.id, observations.c.source).where(observations.c.id.in_(uuids(ids)))
        return {str(r.id): r.source for r in await self._rows(stmt)}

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


def _unit_value(r: Any) -> UnitValue:
    return UnitValue(
        unit_id=str(r.id),
        level=r.level,
        label=r.label,
        feature_code=r.feature_code,
        value=r.value,
        details=r.details or {},
        confidence=r.confidence,
        status=r.status,
        observation_ids=tuple(str(i) for i in r.observation_ids),
        facade_side=r.facade_side,
        floor_from=r.floor_from,
        floor_to=r.floor_to,
    )
