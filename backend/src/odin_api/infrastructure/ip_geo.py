"""Геолокация IP посетителей для аудита: ip-api.com (бесплатно, 45 запросов/мин, названия по-русски), один раз на IP.

Внутренние адреса (Docker, localhost) не запрашиваются. Сбой сервиса не влияет на ответ API — запись пропускается.
"""

import asyncio
import ipaddress
from typing import Any

import httpx
import structlog
from odin_common.db.service_tables import client_geo
from sqlalchemy import exists, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

# ponytail: бесплатный план — только HTTP и 45/мин; при росте трафика — офлайн mmdb (DB-IP lite)
URL = "http://ip-api.com/json/{ip}"
FIELDS = "status,message,country,countryCode,regionName,city,lat,lon,timezone,isp,org,as,mobile,proxy,hosting,query"


class IpGeo:
    def __init__(self, engine: AsyncEngine, client: httpx.AsyncClient | None = None) -> None:
        self.engine = engine
        self.client = client or httpx.AsyncClient(timeout=5.0)
        self.seen: set[str] = set()  # ponytail: попытка на IP за жизнь процесса; неудача повторится после рестарта
        self.pending: set[asyncio.Task[None]] = set()

    def remember(self, ip: str | None) -> None:
        if not ip or ip in self.seen or not _public(ip):
            return
        self.seen.add(ip)
        task = asyncio.create_task(self._lookup(ip))
        self.pending.add(task)
        task.add_done_callback(self.pending.discard)

    async def _lookup(self, ip: str) -> None:
        try:
            async with self.engine.connect() as conn:
                if (await conn.execute(select(exists().where(client_geo.c.ip == ip)))).scalar():
                    return
            resp = await self.client.get(URL.format(ip=ip), params={"fields": FIELDS, "lang": "ru"})
            data = resp.json()
            if data.get("status") != "success":
                raise ValueError(data.get("message", f"HTTP {resp.status_code}"))
            async with self.engine.begin() as conn:
                await conn.execute(insert(client_geo).values(**_row(ip, data)).on_conflict_do_nothing())
        except (httpx.HTTPError, ValueError, SQLAlchemyError, OSError) as exc:
            structlog.get_logger().warning("ip_geo_failed", ip=ip, error=str(exc)[:200])


def _public(ip: str) -> bool:
    try:
        return ipaddress.ip_address(ip).is_global
    except ValueError:
        return False


def _row(ip: str, d: dict[str, Any]) -> dict[str, Any]:
    return {
        "ip": ip,
        "country": d.get("country"),
        "country_code": d.get("countryCode"),
        "region": d.get("regionName"),
        "city": d.get("city"),
        "lat": d.get("lat"),
        "lon": d.get("lon"),
        "timezone": d.get("timezone"),
        "isp": d.get("isp"),
        "org": d.get("org"),
        "asn": d.get("as"),
        "mobile": d.get("mobile"),
        "proxy": d.get("proxy"),
        "hosting": d.get("hosting"),
        "raw": d,
    }
