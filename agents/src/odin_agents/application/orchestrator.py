"""Оркестратор: fan_out (collect по юнитам), засев всех признаков, актуализация (refresh), reverify-all."""

from typing import Any

from odin_common.catalog import FeatureSpec, unit_level

from odin_agents.application.context import PRIORITY_COLLECT, PRIORITY_INTERACTIVE, PRIORITY_REFRESH, Ctx
from odin_agents.application.ports import DeadLetter, Job, Repo


def collect_key(unit_id: str, code: str, version: int, refresh: str = "") -> str:
    return f"collect:{unit_id}:{code}:v{version}:{refresh}"


async def enqueue_collect(
    repo: Repo, unit_id: str, spec: FeatureSpec, refresh: str = "", priority: int = PRIORITY_COLLECT
) -> bool:
    payload: dict[str, Any] = {"unit_id": unit_id, "feature_code": spec.code, "spec_version": spec.version}
    if refresh:
        payload["refresh"] = refresh
    return await repo.enqueue("collect", payload, collect_key(unit_id, spec.code, spec.version, refresh), priority)


async def handle_fan_out(ctx: Ctx, job: Job) -> dict[str, Any]:
    code = job.payload["feature_code"]
    async with ctx.uow() as repo:
        spec = await repo.get_spec(code)
        if spec is None:
            raise DeadLetter(f"нет признака {code}")
        units = await fanout_units(repo, spec, job.payload)
        created = 0
        for unit_id in units:
            created += await enqueue_collect(repo, unit_id, spec)
    return {"units": len(units), "collect_jobs": created}


async def fanout_units(repo: Repo, spec: FeatureSpec, payload: dict[str, Any]) -> list[str]:
    level = unit_level(spec.level)
    target = payload.get("unit_id")
    if target:
        unit = await repo.get_unit(str(target))
        if unit is None or unit.level != level:
            raise DeadLetter("Юнит не найден или его уровень не подходит признаку")
        return [unit.id]
    if payload.get("all_units"):  # только seed (CLI оператора): признак каталога считается для всех юнитов уровня
        return await repo.unit_ids(level, limit=None)
    limit = min(max(int(payload.get("limit", 20)), 1), 100)
    if "hotel_ids" in payload:
        found: list[str] = []
        for hid in list(dict.fromkeys(payload["hotel_ids"]))[:5]:
            found.extend(u.id for u in await repo.hotel_units(hid) if u.level == level)
        return found[:limit]
    return await repo.unit_ids(level, limit=limit)


async def seed_all(ctx: Ctx) -> int:
    """Стартовый засев: fan_out по всем признакам и всем юнитам (повтор в ту же минуту — no-op; collect-ключи
    идемпотентны, так что повторный засев добавляет задачи только для новых юнитов и признаков). Обычный fan_out
    ограничен 20 юнитами (новый признак из поиска не должен запускать тысячи задач), но новый YAML каталога иначе
    навсегда остался бы посчитанным у 20 отелей: refresh перепроверяет только уже существующие значения."""
    stamp = ctx.clock.now().strftime("%Y%m%d%H%M")
    async with ctx.uow() as repo:
        n = 0
        for spec in await repo.list_specs():
            n += await repo.enqueue(
                "fan_out",
                {"feature_code": spec.code, "spec_version": spec.version, "all_units": True},
                f"fanout:{spec.code}:v{spec.version}:seed{stamp}",
                PRIORITY_INTERACTIVE,
            )
    return n


async def run_refresh(ctx: Ctx) -> dict[str, int]:
    """Истёкший next_check_at → stale (+история); unknown к перепроверке; новая source_version → collect (refresh)."""
    now = ctx.clock.now()
    token = now.strftime("%Y%m%d%H")
    async with ctx.uow() as repo:
        stale = await repo.mark_stale(now)
        unknown = await repo.due_unknown(now)  # не stale: значения нет, пора собрать заново
        outdated = [(u, c) for u, c, _ in await repo.outdated_by_source()]
        specs: dict[str, FeatureSpec | None] = {}
        jobs = 0
        due = list(dict.fromkeys([*stale, *unknown, *outdated]))
        for unit_id, code in due:
            if jobs >= ctx.refresh_batch_size:
                break
            if code not in specs:
                specs[code] = await repo.get_spec(code)
            spec = specs[code]
            if spec is not None:
                jobs += await enqueue_collect(repo, unit_id, spec, f"r{token}", PRIORITY_REFRESH)
    return {"stale": len(stale), "unknown": len(unknown), "outdated_source": len(outdated), "jobs": jobs}


async def handle_refresh(ctx: Ctx, job: Job) -> dict[str, Any]:
    return dict(await run_refresh(ctx))


async def reverify_all(ctx: Ctx) -> int:
    """Пересвернуть все значения по текущим правилам свёртки (после смены логики fold/trust).
    Ключ несёт метку запуска (до секунды): повторный запуск позже снова ставит задачи, в ту же секунду — no-op."""
    stamp = ctx.clock.now().strftime("%Y%m%d%H%M%S")
    async with ctx.uow() as repo:
        n = 0
        for unit_id, code in await repo.value_pairs():
            n += await repo.enqueue(
                "verify", {"unit_id": unit_id, "feature_code": code}, f"verify:{unit_id}:{code}:reverify{stamp}"
            )
    return n


async def recollect(ctx: Ctx, codes: list[str]) -> int:
    """Пересобрать уже собранные значения признаков (сменилась логика инструмента, а версия спеки — нет).
    Новые юниты без значений подхватывает seed; ключ с меткой запуска, как у reverify_all."""
    stamp = ctx.clock.now().strftime("%Y%m%d%H%M%S")
    async with ctx.uow() as repo:
        specs = {c: s for c in codes if (s := await repo.get_spec(c)) is not None}
        return sum(
            [await enqueue_collect(repo, u, specs[c], f"re{stamp}") for u, c in await repo.value_pairs() if c in specs]
        )
