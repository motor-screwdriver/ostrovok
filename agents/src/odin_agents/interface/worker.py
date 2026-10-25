"""Воркер-луп: N корутин берут задачи из очереди; сопровождение — возврат зависших, расписание refresh, метрики."""

import asyncio
import time

import structlog

from odin_agents.application.dispatch import run_job
from odin_agents.application.ports import DeadLetter, Job, Retry
from odin_agents.bootstrap import App
from odin_agents.metrics import JOB_DURATION, JOB_ERRORS, JOBS_DEPTH

log = structlog.get_logger()
MAINTENANCE_S = 15.0
# Исследование отеля (план/обогащение/формулировки) тратит квоту LLM: при её исчерпании новые не берём.
LLM_HEAVY_KINDS = ("collect", "composite")


async def process(app: App, job: Job) -> str:
    """Выполнить одну задачу и записать исход → done | retry | limit_wait | dead."""
    structlog.contextvars.bind_contextvars(job_id=job.id, kind=job.kind)
    started, outcome = time.perf_counter(), "done"
    try:
        async with app.queue.processing(job) as owned:
            if not owned:
                return "lost"
            result = await asyncio.wait_for(run_job(app.ctx, job), app.settings.job_timeout_s)
            await app.queue.done(job, result)
    except DeadLetter as exc:
        outcome = await app.queue.fail(job, str(exc), dead=True)
        log.warning("job_dead", error=str(exc))
    except Retry as exc:
        if exc.defer:  # квота LLM: job ждёт восстановления (в БД остаётся queued), attempts не тратятся
            wait_s = exc.retry_after_s or 60.0
            await app.queue.defer(job, str(exc), wait_s)
            app.llm_wait_until = max(app.llm_wait_until, app.ctx.clock.now().timestamp() + wait_s)
            outcome = "limit_wait"
            log.warning("job_limit_wait", retry_after_s=exc.retry_after_s)
        else:
            outcome = await app.queue.fail(job, str(exc), retry_after_s=exc.retry_after_s)
            log.warning("job_deferred", retry_after_s=exc.retry_after_s, outcome=outcome)
    except Exception as exc:
        outcome = await app.queue.fail(job, f"{type(exc).__name__}: {exc}")
        log.warning("job_failed", error=str(exc), outcome=outcome)
    finally:
        structlog.contextvars.unbind_contextvars("job_id", "kind")
    outcome = {"queued": "retry"}.get(outcome, outcome)
    JOB_DURATION.labels(job.kind, outcome).observe(time.perf_counter() - started)
    if outcome != "done":
        JOB_ERRORS.labels(job.kind, outcome).inc()
    return outcome


async def drain_one(app: App) -> bool:
    # Пауза ограничивает число одновременно исследуемых отелей при маленькой квоте: research не берём,
    # служебные задачи (verify, отельер, refresh) идут. Пауза в памяти процесса; shortcut: после
    # рестарта воркер сделает один лишний цикл задачи до первого LLMDeferred, потолок — MAX_DEFERS.
    paused = app.ctx.clock.now().timestamp() < app.llm_wait_until
    job = await app.queue.claim(skip=LLM_HEAVY_KINDS if paused else ())
    if job is None:
        return False
    await process(app, job)
    return True


async def worker(app: App, stop: asyncio.Event) -> None:
    while not stop.is_set():
        try:
            busy = await drain_one(app)
        except Exception:
            log.exception("worker_db_error")
            busy = False
        if not busy:
            await asyncio.sleep(app.settings.poll_s)


_seen: set[tuple[str, str]] = set()


def publish_depth(rows: list[tuple[str, str, int]]) -> None:
    """Глубина очереди по kind/status; пропавшие из выборки пары обнуляем, иначе в метриках остаются старые значения."""
    now = {(k, s): n for k, s, n in rows}
    for key in _seen | set(now):
        JOBS_DEPTH.labels(*key).set(now.get(key, 0))
    _seen.update(now)


async def maintenance(app: App, stop: asyncio.Event) -> None:
    next_refresh = 0.0
    while not stop.is_set():
        try:
            if n := await app.queue.requeue_stale():
                log.warning("jobs_requeued_after_lease", count=n)
            publish_depth(await app.queue.depth())
            if app.settings.refresh_interval_s > 0 and time.monotonic() >= next_refresh:  # 0 — актуализация выключена
                await enqueue_refresh(app)
                next_refresh = time.monotonic() + app.settings.refresh_interval_s
        except Exception:
            log.exception("maintenance_error")
        await asyncio.sleep(MAINTENANCE_S)


async def enqueue_refresh(app: App) -> None:
    async with app.ctx.uow() as repo:
        await repo.enqueue("refresh", {}, f"refresh:{app.ctx.clock.now():%Y%m%d%H}", 200)
