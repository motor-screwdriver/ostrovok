"""Кабинет отельера: вопросы, ответы, факты, подтверждение/исправление значения."""

import re
from typing import Any

from odin_common.clock import Clock

from odin_api.application.errors import InvalidInput, NotFound, VersionConflict
from odin_api.application.hotelier_access import HotelierAccess
from odin_api.application.ports import CatalogStore, HotelierStore, HotelStore, Json

CODE = re.compile(r"^[a-z][a-z0-9_]{2,47}$")
MISSED_WINDOW_DAYS = 30
MISSED_QUERIES_LIMIT = 10  # верх списка: остальное отельер увидит, закрыв верхние


class HotelierService:
    def __init__(
        self,
        store: HotelierStore,
        hotels: HotelStore,
        catalog: CatalogStore,
        clock: Clock,
        access: HotelierAccess | None = None,
    ) -> None:
        self.store, self.hotels, self.catalog, self.clock = store, hotels, catalog, clock
        self.access = access or HotelierAccess(None)

    async def hotel_list(self) -> list[Json]:
        return await self.store.hotels()

    async def questions(self, hotel_id: str, status: str | None, token: str | None = None) -> list[Json]:
        """Вопросы по ценности: сначала те, о которых чаще спрашивали гости, у которых отель был в выдаче."""
        await self._hotel(hotel_id, token)
        demand = await self._demand(hotel_id)
        rows = [{**r, "demand": demand.get(r["feature_code"], 0)} for r in await self.store.questions(hotel_id, status)]
        return sorted(rows, key=lambda r: -r["demand"])  # sorted устойчив: внутри равного спроса — новые первыми

    async def question(self, question_id: str, token: str | None = None) -> Json:
        found = await self.store.question(question_id)
        if found is None:
            raise NotFound("Вопрос не найден", {"question_id": question_id})
        self.access.check(found["hotel_id"], token)
        return found

    async def answer(self, question_id: str, text: str, token: str | None = None) -> Json:
        if self.access.enabled:
            await self.question(question_id, token)
        result = await self.store.answer(question_id, text.strip(), self.clock.now())
        if result == "missing":
            raise NotFound("Вопрос не найден", {"question_id": question_id})
        if isinstance(result, str):  # статус вопроса, который уже нельзя отвечать
            raise VersionConflict("На этот вопрос уже ответили или он закрыт", {"status": result})
        return result

    async def facts(self, hotel_id: str, token: str | None = None) -> list[Json]:
        await self._hotel(hotel_id, token)
        views = await self.hotels.feature_views([hotel_id])
        return [{k: v for k, v in view.items() if k != "hotel_id"} for view in views]

    async def passport(self, hotel_id: str, token: str | None = None) -> Json:
        """Паспорт отельера: готовность данных и запросы гостей, по которым у отеля нет данных."""
        await self._hotel(hotel_id, token)
        specs = await self.catalog.specs()
        known = {v["feature_code"] for v in await self.hotels.feature_views([hotel_id]) if v["status"] == "known"}
        return {
            "readiness": {"known": len(known & {code for code, _ in specs}), "total": len(specs)},
            "missed_queries": await self._missed_queries(hotel_id, known, dict(specs)),
            "chat_questions": await self._chat_questions(hotel_id),
        }

    async def _chat_questions(self, hotel_id: str) -> list[Json]:
        """Вопросы из чата отеля, на которые не нашлось фактов: отельер видит, чего гостям не хватило."""
        stats: dict[str, Json] = {}
        for row in await self.store.chat_questions(hotel_id, MISSED_WINDOW_DAYS, 200):
            key = " ".join(row["question"].lower().split()).rstrip(" ?!.")
            entry = stats.setdefault(
                key,
                {"question": row["question"], "times_asked": 0, "last_at": row["created_at"]},
            )
            entry["times_asked"] += 1  # строки по убыванию даты: setdefault держит последнюю формулировку
        return sorted(stats.values(), key=lambda s: -s["times_asked"])[:MISSED_QUERIES_LIMIT]

    async def _missed_queries(self, hotel_id: str, known: set[str], specs: dict[str, Json]) -> list[Json]:
        """Поиски, где отель был в выдаче, но по условию у него нет данных: счётчик и последняя фраза."""
        stats: dict[str, Json] = {}
        for row in await self.store.searched_queries(hotel_id, MISSED_WINDOW_DAYS, 200):
            for code in _asked(row) - known:
                entry = stats.setdefault(
                    code,
                    {
                        "feature_code": code,
                        "title": (specs.get(code) or {}).get("title_ru") or code,
                        "times_asked": 0,
                        "last_query": row["query"],
                        "last_at": row["created_at"],
                    },
                )
                entry["times_asked"] += 1  # строки по убыванию даты: setdefault держит последнюю
        return sorted(stats.values(), key=lambda s: -s["times_asked"])[:MISSED_QUERIES_LIMIT]

    async def review(self, hotel_id: str, code: str, body: dict[str, Any], token: str | None = None) -> Json:
        await self._hotel(hotel_id, token)
        if not CODE.match(code):
            raise NotFound("Признак не найден", {"feature_code": code})
        if body["action"] == "correct" and body.get("value") is None and not (body.get("text") or "").strip():
            raise InvalidInput("Для исправления укажите значение или текст")
        row = await self.store.fact_row(hotel_id, code, body.get("unit_id"))
        if row is None:
            raise NotFound("У отеля нет такого факта", {"feature_code": code})
        if isinstance(row, str):
            raise InvalidInput("У отеля несколько юнитов с этим признаком: укажите unit_id", {"feature_code": code})
        if row["version"] != body["expected_version"]:
            raise VersionConflict(
                "Значение изменилось с момента чтения, обновите страницу",
                {"current_version": row["version"], "expected_version": body["expected_version"]},
            )
        payload = {
            "hotel_id": hotel_id,
            "feature_code": code,
            "unit_id": row["unit_id"],
            "action": body["action"],
            "value": body.get("value"),
            "text": body.get("text"),
            "expected_version": row["version"],
        }
        return {"status": "accepted", "job_id": await self.store.enqueue_review(payload)}

    async def _demand(self, hotel_id: str) -> dict[str, int]:
        """Сколько поисков за окно спрашивали признак, когда отель был в выдаче."""
        counts: dict[str, int] = {}
        for row in await self.store.searched_queries(hotel_id, MISSED_WINDOW_DAYS, 200):
            for code in _asked(row):
                counts[code] = counts.get(code, 0) + 1
        return counts

    async def _hotel(self, hotel_id: str, token: str | None = None) -> None:
        if not await self.store.hotel_exists(hotel_id):
            raise NotFound("Отель не найден", {"hotel_id": hotel_id})
        self.access.check(hotel_id, token)


def _asked(row: Json) -> set[str]:
    parsed = row["parsed"]
    return {str(c.get("feature_code")) for c in [*parsed.get("must", []), *parsed.get("nice", [])]}
