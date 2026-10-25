"""Каталог признаков и запросы на новые признаки (агент нового признака работает асинхронно через jobs)."""

import hashlib
import re

from odin_common.feature_policy import safe_feature_text
from odin_common.llm import normalize_text

from odin_api.application.errors import InvalidInput, NotFound
from odin_api.application.ports import CatalogStore, Json
from odin_api.domain.entries import to_entry
from odin_api.domain.models import Ranked
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.query_safety import unsafe_query

REQUEST_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
EXISTING = "existing-"
CODE = re.compile(r"^[a-z][a-z0-9_]{2,47}$")


def request_id_for(text: str) -> str:
    """Один и тот же текст (после нормализации) — один запрос: идемпотентность на уровне очереди."""
    canonical = " ".join(re.findall(r"\w+", normalize_text(text)))
    return "nf-" + hashlib.sha1(canonical.encode()).hexdigest()[:16]


class CatalogService:
    def __init__(self, store: CatalogStore) -> None:
        self.store = store

    async def features(self) -> list[Json]:
        return await self.store.features()

    async def feature(self, code: str) -> Json:
        found = await self.store.feature(code) if CODE.match(code) else None
        if found is None:
            raise NotFound("Такого признака нет в каталоге", {"code": code})
        return found

    async def request_feature(self, text: str, hotel_ids: list[str] | None = None) -> Json:
        """Признак уже есть (по коду или синонимам) → reused; иначе задача `new_feature` в очереди."""
        if unsafe_query(text) or not safe_feature_text(text):
            raise InvalidInput("Назовите конкретное допустимое удобство отеля")
        entries = [to_entry(code, spec) for code, spec in await self.store.specs()]
        for e in entries:
            if normalize_text(text) in (e.code, normalize_text(e.title)):
                return {"request_id": EXISTING + e.code, "reused": True, "feature_code": e.code}
        parsed = parse_rules(text, entries, [])
        found = [*parsed.must, *parsed.nice]
        if found and not parsed.unmapped:
            return {
                "request_id": EXISTING + found[0].feature_code,
                "reused": True,
                "feature_code": found[0].feature_code,
            }
        request_id = request_id_for(text)
        await self.store.enqueue_new_feature(request_id, " ".join(text.split()), hotel_ids)
        return {"request_id": request_id, "reused": False, "feature_code": None}

    async def progress(self, request_id: str) -> Json:
        if not REQUEST_ID.match(request_id):
            raise NotFound("Запрос на признак не найден", {"request_id": request_id})
        if request_id.startswith(EXISTING):
            return await self._existing(request_id)
        job = await self.store.request_job(request_id)
        if job is None:
            raise NotFound("Запрос на признак не найден", {"request_id": request_id})
        result = job.get("result") or {}
        code = result.get("feature_code")
        status = result.get("status") or _job_status(job["status"])
        out: Json = {
            "request_id": request_id,
            "status": status,
            "feature_code": code,
            "spec": None,
            "reason": result.get("reason") or (job.get("last_error") if status in {"rejected", "failed"} else None),
            "total": 0,
            "done": 0,
            "failed": 0,
            "coverage": 0.0,
        }
        if code:
            await self._fill_progress(out, code)
        return out

    async def _existing(self, request_id: str) -> Json:
        code = request_id[len(EXISTING) :]
        info = await self.store.feature(code) if CODE.match(code) else None
        if info is None:
            raise NotFound("Запрос на признак не найден", {"request_id": request_id})
        out: Json = {
            "request_id": request_id,
            "status": "ready",
            "feature_code": code,
            "spec": None,
            "reason": None,
            "total": 0,
            "done": 0,
            "failed": 0,
            "coverage": 0.0,
        }
        await self._fill_progress(out, code)
        return out

    async def _fill_progress(self, out: Json, code: str) -> None:
        info = await self.store.feature(code)
        jobs = await self.store.collect_progress(code)
        total, done, failed = jobs["total"], jobs["done"], jobs["failed"]
        cov = (info or {}).get("coverage") or {}
        units = cov.get("units_total") or 0
        out.update(
            total=total,
            done=done,
            failed=failed,
            spec=(info or {}).get("spec"),
            coverage=round(min(cov.get("known", 0) / units, 1.0), 4) if units else 0.0,
        )
        if out["status"] == "computing" and total and done + failed >= total:
            out["status"] = "ready"

    async def pending(self, texts: list[str], create: bool, hotel_ids: list[str] | None = None) -> list[Json]:
        """Only concrete safe requests may be proposed; creation requires confirmation."""
        out = []
        for text in texts[:3]:
            if unsafe_query(text) or not safe_feature_text(text) or len(normalize_text(text)) < 3:
                continue
            request_id = request_id_for(text)
            existing = await self.store.request_job(request_id) if not create else None
            if create:
                accepted = await self.request_feature(text, hotel_ids)
                request_id = accepted["request_id"]
            if create or existing:
                progress = await self.progress(request_id)
                out.append(
                    {
                        "text": text,
                        "request_id": request_id,
                        "feature_code": progress["feature_code"],
                        "status": progress["status"],
                        "message": progress.get("reason"),
                    }
                )
            else:
                out.append(
                    {
                        "text": text,
                        "request_id": None,
                        "feature_code": None,
                        "status": "proposed",
                        "message": "Можно создать новый признак и исследовать ограниченный набор отелей",
                    }
                )
        return out

    async def research_missing(self, ranked: list[Ranked]) -> None:
        pairs = sorted(
            {
                (r.hotel_id, m.feature_code)
                for r in ranked[:5]
                for m in r.matches
                if m.status in {"unknown", "conflict"} or m.details.get("knowledge_status") == "stale"
            }
        )
        if pairs:
            await self.store.enqueue_missing(pairs[:20])


def _job_status(status: str) -> str:
    return "failed" if status in ("failed", "dead") else "creating"
