"""Сборка FeatureValueView (значение + наблюдения + конфликт) для карточки, фактов отельера и сравнения."""

from typing import Any

from odin_common.clock import SystemClock
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import features, hotel_media, hotel_source_links, hotelier_questions, observations, units
from sqlalchemy import case, select
from sqlalchemy.ext.asyncio import AsyncConnection

from odin_api.domain.labels import unit_label
from odin_api.domain.media import NEARBY_SOURCE, media_url
from odin_api.infrastructure.common import iso, sid, uuids
from odin_api.infrastructure.knowledge import snapshot, supporting

Json = dict[str, Any]


def observation_view(row: Any) -> Json:
    return {
        "id": str(row.id),
        "unit_id": str(row.unit_id),
        "feature_code": row.feature_code,
        "value": row.value,
        "details": row.details or {},
        "source": row.source,
        "source_version": row.source_version,
        "method": row.method,
        "confidence": row.confidence,
        "evidence": row.evidence or {},
        "observed_at": iso(row.observed_at),
    }


def _conflict(raw: Any, question_id: str | None) -> Json | None:
    values = []
    for v in (raw or {}).get("values") or []:
        if all(v.get(k) is not None for k in ("source", "method", "confidence", "observation_id")):
            values.append({k: v.get(k) for k in ("value", "source", "method", "confidence", "observation_id")})
    return {"values": values, "question_id": question_id} if len(values) >= 2 else None


async def feature_views(conn: AsyncConnection, hotel_ids: list[str], codes: list[str] | None = None) -> list[Json]:
    """Все значения признаков отелей по всем юнитам; у каждого свой `hotel_id` (служебный ключ).

    `codes` — ограничить список признаков (например, частями сценария в поиске)."""
    stmt = (
        select(
            fv,
            units.c.hotel_id,
            units.c.level.label("unit_level"),
            units.c.label.label("unit_name"),
            features.c.spec,
            features.c.version.label("spec_version"),
            features.c.updated_at.label("spec_updated_at"),
        )
        .join(units, units.c.id == fv.c.unit_id)
        .join(features, features.c.code == fv.c.feature_code)
        .where(units.c.hotel_id.in_(uuids(hotel_ids)))
    )
    if codes is not None:
        stmt = stmt.where(features.c.code.in_(codes))
    rows = (await conn.execute(stmt)).all()
    obs_ids = sorted({i for r in rows for i in r.observation_ids})
    obs = {}
    if obs_ids:
        obs = {
            o.id: observation_view(o)
            for o in (await conn.execute(select(observations).where(observations.c.id.in_(obs_ids)))).all()
        }
    questions = await _conflict_questions(conn, hotel_ids)
    raw_obs = await supporting(conn, rows)
    now = SystemClock().now()
    views = [_view(r, obs, questions, snapshot(r, raw_obs, now)) for r in rows]
    return sorted(views, key=lambda v: (v["hotel_id"], v["group"], v["title"].casefold(), v["unit_label"]))


async def _conflict_questions(conn: AsyncConnection, hotel_ids: list[str]) -> dict[tuple[str, str | None], str]:
    q = hotelier_questions
    stmt = select(q.c.id, q.c.feature_code, q.c.unit_id).where(
        q.c.hotel_id.in_(uuids(hotel_ids)), q.c.reason == "conflict", q.c.status.in_(["open", "parsing"])
    )
    return {(r.feature_code, sid(r.unit_id)): str(r.id) for r in (await conn.execute(stmt)).all()}


def _view(r: Any, obs: dict[Any, Json], questions: dict[tuple[str, str | None], str], safe: Json) -> Json:
    spec = r.spec or {}
    schema = spec.get("value_schema") or {}
    details = r.details or {}
    label = unit_label(r.unit_level, r.unit_name, details) or r.unit_name
    return {
        **safe,
        "hotel_id": str(r.hotel_id),
        "unit_id": str(r.unit_id),
        "feature_code": r.feature_code,
        "has_conflict": r.has_conflict and safe["status"] == "conflict",
        "conflict": _conflict(r.conflict, questions.get((r.feature_code, str(r.unit_id)))) if r.has_conflict else None,
        "next_check_at": iso(r.next_check_at),
        "version": r.version,
        "updated_at": iso(r.updated_at),
        "title": spec.get("title_ru") or r.feature_code,
        "group": spec.get("group") or "",
        "level": spec.get("level") or r.unit_level,
        "value_unit": schema.get("unit"),
        "higher_is_better": schema.get("higher_is_better"),
        "unit_label": label,
        "observations": [obs[i] for i in r.observation_ids if i in obs],
    }


#: Порядок фото: галерея Островка, сайт отеля, Commons, Flickr/Openverse, вид рядом. Внутри источника — по url
#: (стабильно), у Островка — по title «Ostrovok 01: …»: порядок его галереи, первое фото главное.
MEDIA_ORDER = (
    case(
        (hotel_media.c.source == "ostrovok", 0),
        (hotel_media.c.source == "hotel_website", 1),
        (hotel_media.c.source == "wikimedia_commons", 2),
        (hotel_media.c.source == NEARBY_SOURCE, 4),
        else_=3,
    ),
    case((hotel_media.c.source == "ostrovok", hotel_media.c.title), else_=hotel_media.c.url),
)


def real_photos_first(rows: list[Any]) -> list[Any]:
    """Вид улицы рядом (NEARBY_SOURCE) — запасное фото: только если у отеля нет ни одного своего."""
    own = [m for m in rows if m.source != NEARBY_SOURCE]
    return own or rows


def media_view(m: Any) -> Json:
    return {"url": media_url(m.url, m.source), "thumb_url": media_url(m.thumb_url, m.source), "source": m.source,
            "license": m.license, "author": m.author, "title": m.title}  # fmt: skip


async def media_and_sources(conn: AsyncConnection, hotel_id: str) -> tuple[list[Json], list[Json]]:
    (hid,) = uuids([hotel_id])
    rows = (await conn.execute(select(hotel_media).where(hotel_media.c.hotel_id == hid).order_by(*MEDIA_ORDER))).all()
    media = [media_view(m) for m in real_photos_first(list(rows))]
    links = hotel_source_links
    sources = [
        {
            "source": s.source,
            "source_id": s.source_id,
            "name": s.name,
            "distance_m": s.distance_m,
            "match_score": s.match_score,
            "raw": s.raw,
        }
        for s in (
            await conn.execute(select(links).where(links.c.hotel_id == hid).order_by(links.c.source, links.c.source_id))
        ).all()
    ]
    return media, sources
