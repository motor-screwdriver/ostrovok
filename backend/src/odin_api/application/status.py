"""Состояние системы для индикатора деградации в UI и /health."""

from typing import Any

from odin_common.clock import Clock

from odin_api.application.ports import Health, McpProbe

Json = dict[str, Any]


class StatusService:
    def __init__(self, health: Health, mcp: McpProbe, llm_mode: str, clock: Clock, cassette_records: int = 0) -> None:
        self.health, self.mcp, self.llm_mode, self.clock = health, mcp, llm_mode, clock
        self.cassette_records = cassette_records  # записей в кассете; в live не используется

    def llm_component(self) -> Json:
        """replay с пустой кассетой (или live без ключа) — это честная деградация, а не «ok»."""
        if self.llm_mode != "replay":
            return {"name": "llm", "kind": "dependency", "status": "ok", "message": f"режим {self.llm_mode}"}
        if self.cassette_records == 0:
            msg = "режим replay: ключа и записей в кассете нет, детерминированные фолбэки"
            return {"name": "llm", "kind": "dependency", "status": "degraded", "message": msg}
        msg = f"режим replay: {self.cassette_records} записей в кассете, при промахе — детерминированные фолбэки"
        return {"name": "llm", "kind": "dependency", "status": "ok", "message": msg}

    async def system_status(self) -> Json:
        db, redis = await self.health.db_ok(), await self.health.redis_ok()
        components = [
            {"name": "postgres", "kind": "dependency", "status": "ok" if db else "down"},
            {
                "name": "redis",
                "kind": "dependency",
                "status": "ok" if redis else "down",
                **({} if redis else {"message": "кэш разбора запросов недоступен, поиск работает без него"}),
            },
            self.llm_component(),
            *await self.mcp.components(),
        ]
        return {"llm_mode": self.llm_mode, "components": components, "generated_at": self.clock.now().isoformat()}

    async def health_report(self) -> tuple[Json, bool]:
        """(тело /health, база доступна)."""
        db, redis = await self.health.db_ok(), await self.health.redis_ok()
        mcp = await self.mcp.components()
        mcp_ok = bool(mcp) and all(c["status"] == "ok" for c in mcp)
        deps = {
            "db": "ok" if db else "down",
            "redis": "ok" if redis else "down",
            "llm": "ok" if self.llm_mode != "replay" else "disabled",
            "mcp": "ok" if mcp_ok else "down",
        }
        if not db:
            return {"status": "down", "deps": deps}, False
        degraded = any(v == "down" for v in deps.values())
        return {"status": "degraded" if degraded else "ok", "deps": deps}, True
