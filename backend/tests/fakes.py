"""Фейки портов application для unit-тестов."""

from datetime import datetime
from typing import Any

from odin_api.application.errors import CacheUnavailable


class MemoryCache:
    def __init__(self, down: bool = False) -> None:
        self.data: dict[str, str] = {}
        self.down = down
        self.gets = 0

    async def get(self, key: str) -> str | None:
        self.gets += 1
        if self.down:
            raise CacheUnavailable
        return self.data.get(key)

    async def set(self, key: str, value: str, ttl_s: int) -> None:
        if self.down:
            raise CacheUnavailable
        self.data[key] = value


class FakeCatalogStore:
    def __init__(self, specs: dict[str, dict[str, Any]], job: dict[str, Any] | None = None) -> None:
        self._specs, self.job = specs, job
        self.enqueued: list[tuple[str, str]] = []
        self.feature_info: dict[str, Any] = {}
        self.missing: list[tuple[str, str]] = []
        self.collect = {"total": 0, "done": 0, "failed": 0}

    async def specs(self) -> list[tuple[str, dict[str, Any]]]:
        return list(self._specs.items())

    async def features(self) -> list[dict[str, Any]]:
        return [{"spec": s, "coverage": {}} for s in self._specs.values()]

    async def feature(self, code: str) -> dict[str, Any] | None:
        if code in self.feature_info:
            return self.feature_info[code]
        return {"spec": self._specs[code], "coverage": {"units_total": 10, "known": 5}} if code in self._specs else None

    async def enqueue_new_feature(self, request_id: str, text: str, hotel_ids: list[str] | None = None) -> None:
        self.enqueued.append((request_id, text))

    async def enqueue_missing(self, pairs: list[tuple[str, str]]) -> None:
        self.missing.extend(pairs)

    async def request_job(self, request_id: str) -> dict[str, Any] | None:
        return self.job

    async def collect_progress(self, code: str) -> dict[str, Any]:
        return self.collect


class FakeHotelierStore:
    def __init__(self) -> None:
        self.row: Any = {"unit_id": "u1", "version": 3}
        self.answer_result: Any = {"id": "q", "status": "parsing"}
        self.reviews: list[dict[str, Any]] = []
        self.exists = True
        self.searched: list[dict[str, Any]] = []

    async def hotels(self) -> list[dict[str, Any]]:
        return []

    async def hotel_exists(self, hotel_id: str) -> bool:
        return self.exists

    async def questions(self, hotel_id: str, status: str | None) -> list[dict[str, Any]]:
        return []

    async def question(self, question_id: str) -> dict[str, Any] | None:
        return None

    async def answer(self, question_id: str, text: str, now: datetime) -> Any:
        return self.answer_result

    async def fact_row(self, hotel_id: str, code: str, unit_id: str | None) -> Any:
        return self.row

    async def enqueue_review(self, payload: dict[str, Any]) -> int:
        self.reviews.append(payload)
        return 42

    async def searched_queries(self, hotel_id: str, days: int, limit: int) -> list[dict[str, Any]]:
        return self.searched

    async def log_chat_question(self, hotel_id: str, question: str) -> None:
        self.chat_logged = getattr(self, "chat_logged", [])
        self.chat_logged.append((hotel_id, question))

    async def chat_questions(self, hotel_id: str, days: int, limit: int) -> list[dict[str, Any]]:
        return getattr(self, "chats", [])
