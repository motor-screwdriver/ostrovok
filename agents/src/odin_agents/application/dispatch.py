"""Реестр обработчиков задач по kind."""

from collections.abc import Awaitable, Callable
from typing import Any

from odin_agents.application.collect_jobs import handle_collect, handle_verify
from odin_agents.application.composite import handle_composite
from odin_agents.application.context import Ctx
from odin_agents.application.hotelier_jobs import handle_answer, handle_ask, handle_fact_review
from odin_agents.application.new_feature import handle_new_feature
from odin_agents.application.orchestrator import handle_fan_out, handle_refresh
from odin_agents.application.ports import DeadLetter, Job
from odin_agents.application.rooms_form import handle_rooms_form
from odin_agents.application.simulator import handle_simulate

Handler = Callable[[Ctx, Job], Awaitable[dict[str, Any]]]
HANDLERS: dict[str, Handler] = {
    "collect": handle_collect,
    "verify": handle_verify,
    "ask_hotelier": handle_ask,
    "simulate_hotelier": handle_simulate,
    "hotelier_answer": handle_answer,
    "fact_review": handle_fact_review,
    "rooms_form": handle_rooms_form,
    "new_feature": handle_new_feature,
    "fan_out": handle_fan_out,
    "composite": handle_composite,
    "refresh": handle_refresh,
}


async def run_job(ctx: Ctx, job: Job) -> dict[str, Any]:
    handler = HANDLERS.get(job.kind)
    if handler is None:
        raise DeadLetter(f"неизвестный тип задачи {job.kind}")
    ctx.limits.begin_job()
    return await handler(ctx, job)
