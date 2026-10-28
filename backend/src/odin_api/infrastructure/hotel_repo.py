"""Чтение отелей: сводки, карточка, наблюдения, районы."""

from typing import Any

from odin_common.db.geo_tables import districts
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import hotel_media, hotels, observations, units
from sqlalchemy import Float, Text, any_, case, cast, exists, or_, select
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine
from sqlalchemy.sql import Select

from odin_api.domain.media import media_url
from odin_api.infrastructure.common import listed, uuids
from odin_api.infrastructure.views import (
    MEDIA_ORDER,
    Json,
    feature_views,
    media_and_sources,
    media_view,
    observation_view,
    real_photos_first,
)

#: Фото в одном рилсе, пока отельер не загрузит больше.
REEL_PHOTOS = 10
#: ponytail: видео распознаём по расширению URL; когда у hotel_media появится kind — читать его.
VIDEO_EXT = (".mp4", ".webm", ".mov")


def _first_photo(column: Any) -> Any:
    """Поле первого фото отеля в порядке MEDIA_ORDER (превью и его источник — для прокси сайта отеля)."""
    first = select(column).where(hotel_media.c.hotel_id == hotels.c.id, hotel_media.c.thumb_url.is_not(None))
    return first.order_by(*MEDIA_ORDER).limit(1).scalar_subquery()


def summary_select() -> Select[Any]:
    """Колонки HotelSummary; район, фото и звёзды — подзапросами, чтобы не плодить строки."""
    district = select(districts.c.name).where(districts.c.code == hotels.c.district_code).scalar_subquery()
    photo, photo_source = _first_photo(hotel_media.c.thumb_url), _first_photo(hotel_media.c.source)
    stars = (
        select(
            case(
                (cast(fv.c.value, Text).op("~")(r"^[0-9]+(\.[0-9]+)?$"), cast(cast(fv.c.value, Text), Float)),
                else_=None,
            )
        )
        .select_from(fv.join(units, units.c.id == fv.c.unit_id))
        .where(
            units.c.hotel_id == hotels.c.id,
            units.c.level == "hotel",
            fv.c.feature_code == "stars_official",
            fv.c.status == "known",  # звёзды из unknown/conflict/stale не показываем
            ~exists().where(
                observations.c.id == any_(fv.c.observation_ids),
                or_(
                    observations.c.evidence["answered_by"].astext.in_(["simulator", "test"]),
                    observations.c.evidence["test"].astext == "true",
                ),
            ),
        )
        .limit(1)
        .scalar_subquery()
    )
    return select(
        hotels.c.id, hotels.c.name, hotels.c.lat, hotels.c.lon, hotels.c.address,
        district.label("district"), photo.label("photo_url"), photo_source.label("photo_source"), stars.label("stars"),
    )  # fmt: skip


def summary_view(r: Any) -> Json:
    return {"id": str(r.id), "name": r.name, "lat": r.lat, "lon": r.lon, "address": r.address,
            "district": r.district, "photo_url": media_url(r.photo_url, r.photo_source), "stars": r.stars}  # fmt: skip


class HotelRepo:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def summaries(self, ids: list[str]) -> dict[str, Json]:
        async with self.engine.connect() as conn:
            return await _summaries(conn, ids)

    async def list_hotels(self, limit: int, offset: int) -> list[Json]:
        stmt = summary_select().where(listed()).order_by(hotels.c.name, hotels.c.id).limit(limit).offset(offset)
        async with self.engine.connect() as conn:
            return [summary_view(r) for r in (await conn.execute(stmt)).all()]

    async def detail(self, hotel_id: str) -> Json | None:
        async with self.engine.connect() as conn:
            found = (await _summaries(conn, [hotel_id])).get(hotel_id)
            if found is None:
                return None
            (hid,) = uuids([hotel_id])
            site = (await conn.execute(select(hotels.c.website).where(hotels.c.id == hid))).scalar_one()
            unit_rows = (await conn.execute(select(units).where(units.c.hotel_id == hid))).all()
            features = [{k: v for k, v in f.items() if k != "hotel_id"} for f in await feature_views(conn, [hotel_id])]
            media, sources = await media_and_sources(conn, hotel_id)
        order = {"hotel": 0, "facade": 1, "floor_band": 2, "room": 3}
        return {
            "hotel": found,
            "website": site,
            "units": sorted((_unit(u) for u in unit_rows), key=lambda u: (order[u["level"]], u["label"], u["id"])),
            "features": features,
            "media": media,
            "sources": sources,
        }

    async def observations(self, hotel_id: str, feature_code: str | None, limit: int, offset: int) -> list[Json] | None:
        (hid,) = uuids([hotel_id])
        stmt = (
            select(observations)
            .join(units, units.c.id == observations.c.unit_id)
            .where(units.c.hotel_id == hid)
            .order_by(observations.c.observed_at.desc(), observations.c.id)
            .limit(limit)
            .offset(offset)
        )
        if feature_code is not None:  # "" — заведомо несуществующий код
            stmt = stmt.where(observations.c.feature_code == feature_code)
        async with self.engine.connect() as conn:
            if (await _summaries(conn, [hotel_id])).get(hotel_id) is None:
                return None
            return [observation_view(o) for o in (await conn.execute(stmt)).all()]

    async def feature_views(self, hotel_ids: list[str], codes: list[str] | None = None) -> list[Json]:
        async with self.engine.connect() as conn:
            return await feature_views(conn, hotel_ids, codes)

    async def reel_media(self, ids: list[str]) -> dict[str, Json]:
        """Медиа для ленты: по отелю одно видео и до REEL_PHOTOS фото; отель без медиа отсутствует."""
        stmt = select(hotel_media).where(hotel_media.c.hotel_id.in_(uuids(ids))).order_by(*MEDIA_ORDER)
        async with self.engine.connect() as conn:
            return _reel_media((await conn.execute(stmt)).all())

    async def locations(self) -> list[Json]:
        stmt = select(districts.c.code, districts.c.name, districts.c.kind, districts.c.parent_code).order_by(
            districts.c.code
        )
        async with self.engine.connect() as conn:
            return [
                {"code": r.code, "name": r.name, "kind": r.kind, "parent_code": r.parent_code}
                for r in (await conn.execute(stmt)).all()
            ]


async def _summaries(conn: AsyncConnection, ids: list[str]) -> dict[str, Json]:
    rows = (await conn.execute(summary_select().where(hotels.c.id.in_(uuids(ids))))).all()
    return {str(r.id): summary_view(r) for r in rows}


def _reel_media(rows: Any) -> dict[str, Json]:
    """Первое видео побеждает, фото — первые REEL_PHOTOS в порядке MEDIA_ORDER; остальное в ленту не попадает."""
    media: dict[str, Json] = {}
    by_hotel: dict[Any, list[Any]] = {}
    for m in rows:
        by_hotel.setdefault(m.hotel_id, []).append(m)
    for m in (m for group in by_hotel.values() for m in real_photos_first(group)):
        reel = media.setdefault(str(m.hotel_id), {"video_url": None, "photos": []})
        if reel["video_url"] is None and m.url.split("?")[0].lower().endswith(VIDEO_EXT):
            reel["video_url"] = media_url(m.url, m.source)
        elif len(reel["photos"]) < REEL_PHOTOS:
            reel["photos"].append(media_view(m))
    return media


def _unit(u: Any) -> Json:
    return {"id": str(u.id), "level": u.level, "label": u.label, "facade_side": u.facade_side,
            "azimuth_deg": u.azimuth_deg, "floor_from": u.floor_from, "floor_to": u.floor_to}  # fmt: skip
