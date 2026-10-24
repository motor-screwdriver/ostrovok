"""Компонент llm в /status: replay с пустой кассетой не может быть «ok»."""

import pytest

from odin_api.application.status import StatusService


def svc(mode: str, records: int) -> StatusService:
    return StatusService(None, None, mode, None, records)  # type: ignore[arg-type]


def test_replay_with_empty_cassette_is_degraded_and_honest():
    c = svc("replay", 0).llm_component()

    assert c["status"] == "degraded" and "фолбэк" in c["message"] and "кассете нет" in c["message"]


def test_replay_with_records_is_ok_but_mentions_fallback_on_miss():
    c = svc("replay", 12).llm_component()

    assert c["status"] == "ok" and "12" in c["message"] and "фолбэки" in c["message"]


@pytest.mark.parametrize("mode", ["live", "record"])
def test_live_modes_are_ok(mode):
    assert svc(mode, 0).llm_component()["status"] == "ok"


async def test_system_status_uses_llm_component():
    class H:
        async def db_ok(self):
            return True

        async def redis_ok(self):
            return True

    class M:
        async def components(self):
            return []

    class Clock:
        def now(self):
            import datetime

            return datetime.datetime(2026, 1, 1, tzinfo=datetime.UTC)

    out = await StatusService(H(), M(), "replay", Clock(), 0).system_status()  # type: ignore[arg-type]

    assert {c["name"]: c["status"] for c in out["components"]}["llm"] == "degraded"
