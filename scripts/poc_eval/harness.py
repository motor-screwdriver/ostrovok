"""Offline ports for production handlers. No DB, network, worker or provider keys."""

from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from odin_agents.application.context import Ctx
from odin_agents.application.ports import CurrentValue, ToolError, Unit
from odin_agents.application.simulator import CabinetChannel
from odin_agents.domain.fold import Obs
from odin_agents.infrastructure.files import (
    LabelTruth,
    load_specs,
    load_tools,
    load_trust,
)
from odin_common.clock import FixedClock
from odin_common.llm.fake import FakeLLM

ROOT = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 10, 25, 12, tzinfo=UTC)


class ReplayMcp:
    def __init__(self, responses):
        self.responses, self.calls, self.failures = responses, [], []

    async def call(self, tool, args):
        self.calls.append({"tool": tool, "args": args})
        reply = self.responses.get(tool)
        if reply is None:
            self.failures.append("not_found: synthetic source")
            raise ToolError("not_found", "synthetic: no independent data")
        if "error" in reply:
            self.failures.append(reply["error"]["message"])
            raise ToolError(**reply["error"])
        return reply


class MemoryRepo:
    def __init__(self, spec):
        self.spec, self.unit = (
            spec,
            Unit("synthetic-unit", "synthetic-hotel", "hotel", "отель"),
        )
        self.obs, self.keys, self.jobs, self.questions, self.value = (
            [],
            set(),
            [],
            [],
            None,
        )

    @asynccontextmanager
    async def uow(self):
        yield self

    async def get_spec(self, code):
        return self.spec

    async def get_unit(self, uid):
        return self.unit

    async def get_plan(self, code, version):
        return [s.model_dump() for s in self.spec.tool_hints]

    async def save_plan(self, *args):
        pass

    async def observations(self, *args):
        return self.obs

    async def insert_observation(self, obs):
        if obs.idempotency_key in self.keys:
            return False
        self.keys.add(obs.idempotency_key)
        self.obs.append(
            Obs(
                str(uuid5(NAMESPACE_URL, obs.idempotency_key)),
                obs.value,
                obs.source,
                obs.method,
                obs.confidence,
                obs.observed_at,
                obs.details,
                obs.evidence,
            )
        )
        return True

    async def record_verification(self, oid, proof):
        self.obs = [replace(o, evidence={**o.evidence, "verification": proof}) if o.id == oid else o for o in self.obs]

    async def last_observation_at(self, *args):
        return str(len(self.obs))

    async def enqueue(self, kind, payload, key, priority=100):
        if any(j[2] == key for j in self.jobs):
            return False
        self.jobs.append((kind, payload, key))
        return True

    async def get_value(self, *args):
        return self.value

    async def save_value(self, uid, code, folded, version, history):
        self.value = CurrentValue(
            folded.value,
            folded.details,
            folded.status,
            version,
            folded.confidence,
            folded.conflict,
            folded.observation_ids,
        )

    async def close_conflict_questions(self, *args):
        return 0

    async def has_open_question(self, *args):
        return bool(self.questions)

    async def list_specs(self):
        return [self.spec]

    async def hotel_units(self, *args):
        return [self.unit]

    async def insert_question(self, row):
        self.questions.append(row)
        return str(len(self.questions))


def context(code, responses):
    spec = next(s for s in load_specs(ROOT / "catalog") if s.code == code)
    repo = MemoryRepo(spec)
    ctx = Ctx(
        repo.uow,
        ReplayMcp(responses),
        FakeLLM(),
        FixedClock(NOW),
        load_trust(ROOT / "catalog"),
        load_tools(ROOT / "contracts"),
        CabinetChannel(),
        LabelTruth(),
        rephrase_questions=False,
    )
    return ctx, repo
