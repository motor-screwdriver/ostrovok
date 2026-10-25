from conftest import put_hotel, put_specs
from fakes import FakeMcp
from helpers import make_app
from odin_common.db import tables as t
from odin_common.llm.fake import FakeLLM
from odin_common.llm.types import LLMDeferred
from sqlalchemy import select

from odin_agents.interface.worker import drain_one


async def test_provider_retry_after_reaches_job_run_after_without_repeated_calls(engine, clock):
    await put_specs(engine, "sea_view")
    _, units = await put_hotel(engine)
    llm = FakeLLM({"plan": LLMDeferred("gemini: HTTP 429", retry_after_s=180)})
    app = make_app(engine, FakeMcp(), clock, llm=llm)
    async with app.ctx.uow() as repo:
        await repo.enqueue("collect", {"unit_id": units["W"], "feature_code": "sea_view", "spec_version": 1}, "one")
    assert await drain_one(app)
    assert not await drain_one(app)
    async with engine.connect() as conn:
        job = (await conn.execute(select(t.jobs))).one()
    assert job.status == "queued" and job.attempts == 1
    assert (job.run_after - job.updated_at).total_seconds() >= 180
    assert len(llm.requests) == 1
