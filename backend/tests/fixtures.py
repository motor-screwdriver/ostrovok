"""Рукотворные данные для integration/contract-тестов: 5 отелей с заранее известным ответом.

H1 Marina Sunset  — d:01, юниты отель/запад/восток: тихо и закат с 5-го этажа запада, пляж 8 мин, собаки до 12 кг
H2 Gracia Quiet   — d:06, тихо, без вида на море, пляж 25 мин, собак нельзя
H3 Raval Noisy    — без district_code, но геометрически в d:01; шумно (известно), пляж 12 мин, про собак ничего
H4 Casa Conflicts — d:06, собаки: конфликт источников + открытый вопрос; пляж устарел
H5 Zzz Empty      — d:06, ни одного значения
"""

import uuid
from datetime import UTC, datetime
from typing import Any

from odin_common.db.geo_tables import districts
from odin_common.db.service_tables import jobs, search_log
from odin_common.db.tables import feature_values as fv
from odin_common.db.tables import (
    features,
    hotel_media,
    hotel_source_links,
    hotelier_questions,
    hotels,
    observations,
    units,
)
from sqlalchemy import func, text
from sqlalchemy.ext.asyncio import AsyncEngine

NOW = datetime(2026, 10, 24, 12, 0, tzinfo=UTC)


def uid(name: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"odin-test/{name}")


HOTELS = {
    "h1": ("Hotel Marina Sunset", 41.3790, 2.1900, "d:01"),
    "h2": ("Hotel Gràcia Quiet", 41.4040, 2.1560, "d:06"),
    "h3": ("Hostal Raval Noisy", 41.3800, 2.1700, None),
    "h4": ("Casa Conflicts", 41.4050, 2.1620, "d:06"),
    "h5": ("Zzz Empty", 41.4100, 2.1500, "d:06"),
}
UNITS = [  # key, hotel, level, side, azimuth, floor_from, label
    ("h1.hotel", "h1", "hotel", None, None, None, "отель"),
    ("h1.W", "h1", "facade", "W", 270.0, 1, "западный фасад"),
    ("h1.E", "h1", "facade", "E", 90.0, 1, "восточный фасад"),
    ("h2.hotel", "h2", "hotel", None, None, None, "отель"),
    ("h2.W", "h2", "facade", "W", 270.0, 1, "западный фасад"),
    ("h3.hotel", "h3", "hotel", None, None, None, "отель"),
    ("h3.W", "h3", "facade", "W", 270.0, 1, "западный фасад"),
    ("h4.hotel", "h4", "hotel", None, None, None, "отель"),
    ("h5.hotel", "h5", "hotel", None, None, None, "отель"),
]
# unit, feature, value, details, confidence, status, source
VALUES: list[tuple[str, str, Any, dict[str, Any], float, str, str]] = [
    ("h1.W", "quiet_side", True, {"db": 47}, 0.9, "known", "bcn_noise_map"),
    ("h1.E", "quiet_side", False, {"db": 68}, 0.9, "known", "bcn_noise_map"),
    ("h1.W", "sunset_view", True, {"from_floor": 5}, 0.8, "known", "dsm_view"),
    ("h1.E", "sunset_view", False, {}, 0.8, "known", "dsm_view"),
    ("h1.W", "sea_view", True, {}, 0.85, "known", "dsm_view"),
    (
        "h1.hotel",
        "walk_to_beach",
        8,
        {"distance_m": 600, "beach": "Platja de la Barceloneta"},
        0.9,
        "known",
        "graphhopper",
    ),
    ("h1.hotel", "pets_allowed", True, {"max_weight_kg": 12}, 0.95, "known", "hotelier"),
    ("h1.hotel", "kids_playground", 150, {"distance_m": 150, "name": "Plaça del Sortidor"}, 0.8, "known", "osm"),
    ("h1.hotel", "family_quiet", True, {}, 0.9, "known", "rules_composite"),  # pediatric_hospital нет — часть unknown
    ("h2.W", "quiet_side", True, {"db": 50}, 0.9, "known", "bcn_noise_map"),
    ("h2.hotel", "sea_view", False, {}, 0.8, "known", "dsm_view"),
    ("h2.hotel", "walk_to_beach", 25, {"distance_m": 1900}, 0.9, "known", "graphhopper"),
    ("h2.hotel", "pets_allowed", False, {}, 0.95, "known", "hotelier"),
    ("h3.W", "quiet_side", False, {"db": 72}, 0.9, "known", "bcn_noise_map"),
    ("h3.hotel", "walk_to_beach", 12, {"distance_m": 900}, 0.9, "known", "graphhopper"),
    # attention-признаки: заметный дискомфорт предупреждаем в выдаче, даже если о нём не спрашивали
    ("h3.hotel", "tourist_crowd", "high", {"hut_per_km2": 320.0}, 0.7, "known", "city_hut"),
    ("h3.hotel", "construction_nearby", 2, {"nearest_m": 40}, 0.7, "known", "city_construction"),
    (
        "h1.hotel",
        "tourist_crowd",
        "low",
        {"hut_per_km2": 12.0},
        0.7,
        "known",
        "city_hut",
    ),  # спокойный — не предупреждаем
    ("h4.hotel", "pets_allowed", None, {}, 0.5, "conflict", "osm"),
    ("h4.hotel", "walk_to_beach", 10, {}, 0.9, "stale", "graphhopper"),
]
CONFLICT_UNIT, CONFLICT_FEATURE = "h4.hotel", "pets_allowed"


async def seed(engine: AsyncEngine, catalog_dir: Any) -> None:
    from odin_api.infrastructure.catalog_sync import sync_catalog

    async with engine.begin() as conn:
        await conn.execute(text("TRUNCATE hotels, districts, features, jobs, search_log RESTART IDENTITY CASCADE"))
        await sync_catalog(conn, catalog_dir)
        await _geo(conn)
        for key, (name, lat, lon, district) in HOTELS.items():
            await conn.execute(
                hotels.insert().values(
                    id=uid(key), name=name, lat=lat, lon=lon, district_code=district, website=f"https://{key}.example",
                    address=f"c/ {name}",
                    geom=func.ST_Transform(func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326), 25831),
                )
            )  # fmt: skip
        for key, hotel, level, side, az, floor, label in UNITS:
            await conn.execute(
                units.insert().values(id=uid(key), hotel_id=uid(hotel), level=level, facade_side=side,
                                      azimuth_deg=az, floor_from=floor, label=label)
            )  # fmt: skip
        for unit, code, value, details, conf, status, source in VALUES:
            await _value(conn, unit, code, value, details, conf, status, source)
        await _conflict(conn)
        await conn.execute(hotel_media.insert().values(hotel_id=uid("h1"), url="https://img/h1.jpg",
                                                       thumb_url="https://img/h1_t.jpg", source="commons"))  # fmt: skip
        # вид улицы рядом: первый по url, но в превью — последним (MEDIA_ORDER)
        await conn.execute(hotel_media.insert().values(hotel_id=uid("h1"), url="https://img/0_near.jpg",
                                                       thumb_url="https://img/0_near_t.jpg", source="wikimedia_nearby"))  # fmt: skip
        for i in range(11):  # больше потолка рилса (10): проверяем отсечение
            await conn.execute(hotel_media.insert().values(hotel_id=uid("h2"), url=f"https://img/h2_{i:02}.jpg",
                                                           thumb_url=f"https://img/h2_{i:02}_t.jpg", source="commons"))  # fmt: skip
        await conn.execute(hotel_media.insert().values(hotel_id=uid("h2"), url="https://img/h2.webm",
                                                       thumb_url="https://img/h2_t.jpg", source="commons"))  # fmt: skip
        await conn.execute(hotel_source_links.insert().values(hotel_id=uid("h1"), source="osm", source_id="n1",
                                                              name="Marina Sunset", distance_m=3.0, match_score=0.97))  # fmt: skip


async def _geo(conn: Any) -> None:
    for code, name, kind, lon, lat in (
        ("d:01", "Ciutat Vella", "district", 2.18, 41.38),
        ("d:06", "Gràcia", "district", 2.156, 41.404),
    ):
        env = func.ST_Multi(
            func.ST_Transform(func.ST_MakeEnvelope(lon - 0.02, lat - 0.02, lon + 0.02, lat + 0.02, 4326), 25831)
        )
        await conn.execute(districts.insert().values(code=code, name=name, kind=kind,
                                                     geom=func.ST_SetSRID(env, 25831)))  # fmt: skip


async def _value(conn: Any, unit: str, code: str, value: Any, details: dict[str, Any], conf: float, status: str,
                 source: str) -> None:  # fmt: skip
    obs_id = uid(f"obs/{unit}/{code}")
    await conn.execute(
        observations.insert().values(
            id=obs_id, unit_id=uid(unit), feature_code=code, value=value, details=details, source=source,
            source_version="2026-01", method="official_dataset", confidence=conf,
            evidence={"quote": "тест", "params": {"unit": unit}}, observed_at=NOW,
            idempotency_key=f"test:{unit}:{code}",
        )
    )  # fmt: skip
    await conn.execute(
        fv.insert().values(unit_id=uid(unit), feature_code=code, value=value, details=details, confidence=conf,
                           status=status, observation_ids=[obs_id], version=3, updated_at=NOW)
    )  # fmt: skip


async def _conflict(conn: Any) -> None:
    second = uid("obs/h4/second")
    first = uid(f"obs/{CONFLICT_UNIT}/{CONFLICT_FEATURE}")
    await conn.execute(
        observations.insert().values(
            id=second, unit_id=uid(CONFLICT_UNIT), feature_code=CONFLICT_FEATURE, value=False, source="hotelier",
            source_version="1", method="hotelier", confidence=0.6, observed_at=NOW, idempotency_key="test:h4:second",
        )
    )  # fmt: skip
    conflict = {"values": [
        {"value": True, "source": "osm", "method": "osm_tag", "confidence": 0.5, "observation_id": str(first)},
        {"value": False, "source": "hotelier", "method": "hotelier", "confidence": 0.6, "observation_id": str(second)},
    ]}  # fmt: skip
    await conn.execute(observations.update().where(observations.c.id == first).values(value=True))
    await conn.execute(
        fv.update().where(fv.c.unit_id == uid(CONFLICT_UNIT), fv.c.feature_code == CONFLICT_FEATURE)
        .values(has_conflict=True, conflict=conflict, observation_ids=[first, second])
    )  # fmt: skip
    await conn.execute(
        hotelier_questions.insert().values(
            id=uid("q/conflict"), hotel_id=uid("h4"), feature_code=CONFLICT_FEATURE, unit_id=uid(CONFLICT_UNIT),
            reason="conflict", question="Можно ли с собакой?", context={"values": [True, False]},
        )
    )  # fmt: skip
    await conn.execute(
        hotelier_questions.insert().values(
            id=uid("q/closed"), hotel_id=uid("h4"), feature_code="walk_to_beach", reason="manual",
            question="Сколько до пляжа?", status="closed",
        )
    )  # fmt: skip


__all__ = ["HOTELS", "NOW", "features", "jobs", "search_log", "seed", "uid"]
