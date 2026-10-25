"""Симулятор отельера: персона отеля отвечает по скрытой правде (data/labels), иногда расплывчато или с ошибкой.
Тот же порт HotelierChannel, что и кабинет; включается HOTELIER_SIMULATOR=1."""

import hashlib
import random
from typing import Any

from odin_common.catalog import FeatureSpec
from odin_common.llm import LLMRequest

from odin_agents.application.context import PRIORITY_INTERACTIVE, Ctx
from odin_agents.application.llm_call import call_json
from odin_agents.application.ports import DeadLetter, Job, Repo
from odin_agents.domain.fold import Scalar

VAGUE_SHARE, ERROR_SHARE = 0.08, 0.15  # ~8% расплывчато, ещё ~7% с ошибкой
VAGUE = {
    "pets_allowed": "Ну, смотря какая собака…",
    "_": "Сложно сказать, зависит от номера — надо уточнить у коллег.",
}


class SimulatorChannel:
    async def deliver(self, repo: Repo, question_id: str) -> None:
        await repo.enqueue(
            "simulate_hotelier", {"question_id": question_id}, f"sim:{question_id}", PRIORITY_INTERACTIVE
        )


class CabinetChannel:
    """Реальный канал: вопрос просто лежит в hotelier_questions, отельер отвечает в кабинете."""

    async def deliver(self, repo: Repo, question_id: str) -> None:
        return None


def _yes_phrase(code: str, rng: random.Random) -> str:
    floor = rng.randint(2, 7)
    if code == "pets_allowed":
        return f"Да, но только маленькие собаки до {rng.choice([5, 8, 10])} кг, {rng.choice([10, 15, 20])} € в сутки."
    if code in ("sea_view", "sunset_view", "landmark_view"):
        return f"Да, видно, начиная с {floor}-го этажа."
    if code == "quiet_side":
        return "Да, на этой стороне тихо, окна выходят во двор."
    return rng.choice(["Да, конечно.", "Да, есть.", "Да."])


def _no_phrase(code: str, rng: random.Random) -> str:
    if code == "quiet_side":
        return "Нет, ночью шумно — слышно улицу."
    if code == "pets_allowed":
        return "Нет, к сожалению, животных не принимаем."
    return rng.choice(["Нет.", "К сожалению, нет.", "Нет, такого у нас нет."])


def persona_answer(spec: FeatureSpec, truth: Scalar, rng: random.Random) -> tuple[str, str]:
    """→ (текст ответа, режим: exact | vague | wrong)."""
    roll = rng.random()
    if roll < VAGUE_SHARE:
        return VAGUE.get(spec.code, VAGUE["_"]), "vague"
    mode = "wrong" if roll < ERROR_SHARE else "exact"
    if isinstance(truth, bool):
        said = (not truth) if mode == "wrong" else truth
        return (_yes_phrase(spec.code, rng) if said else _no_phrase(spec.code, rng)), mode
    if isinstance(truth, int | float):
        val = round(truth * 1.5) if mode == "wrong" else truth
        return f"Примерно {val} {spec.value_schema.unit or ''}".strip() + ".", mode
    if spec.code == "rooms_facing":
        return f"Это номера {str(truth).replace('-', '–')}.", mode
    return f"{truth}.", mode


def _rng(seed: int, *parts: str) -> random.Random:
    digest = hashlib.sha256(":".join([str(seed), *parts]).encode()).hexdigest()
    return random.Random(int(digest[:16], 16))


async def _llm_voice(ctx: Ctx, spec: FeatureSpec, question: str, draft: str) -> str:
    req = LLMRequest(
        purpose="hotelier_sim",
        tier="fast",
        system="Ты администратор отеля. Перескажи черновик ответа своими словами по-русски, коротко, "
        "не меняя смысла и чисел.",
        user=f"Вопрос: {question}\nЧерновик ответа: {draft}",
        schema={
            "type": "object",
            "additionalProperties": False,
            "required": ["answer"],
            "properties": {"answer": {"type": "string"}},
        },
        replay_key=f"{spec.code}\n{draft}",
    )
    said = await call_json(ctx.llm, req, lambda d: str(d["answer"]).strip() or _raise(), ctx.limits.budget())
    return said or draft


def _raise() -> str:
    raise ValueError("пустой ответ")


async def handle_simulate(ctx: Ctx, job: Job) -> dict[str, Any]:
    qid = job.payload["question_id"]
    async with ctx.uow() as repo:
        q = await repo.get_question(qid)
        spec = await repo.get_spec(q["feature_code"]) if q else None
        unit = await repo.get_unit(q["unit_id"]) if q and q.get("unit_id") else None
    if q is None or spec is None:
        raise DeadLetter(f"нет вопроса {qid}")
    if q.get("answered_by") not in (None, "simulator") or q.get("status") != "open":
        return {"skipped": "вопрос уже получил ответ"}
    side = unit.facade_side if unit and unit.level == "facade" and unit.facade_side else "hotel"
    rng = _rng(ctx.seed, q["hotel_id"], spec.code, side)
    has, truth = ctx.truth.truth(q["hotel_id"], side, spec.code)
    if not has or truth is None:  # правды нет — не выдумываем: вопрос ждёт настоящего отельера в кабинете
        return {"skipped": "нет правды в разметке"}
    draft, mode = persona_answer(spec, truth, rng)
    text = await _llm_voice(ctx, spec, q["question"], draft)
    if q.get("answer_text") == text:  # тот же ответ уже разобран: статус не трогаем, иначе вопрос зависнет в parsing
        return {"skipped": "такой ответ уже был", "answer": text}
    key = f"answer:{qid}:{hashlib.sha1(text.encode()).hexdigest()}"
    async with ctx.uow() as repo:
        latest = await repo.get_question(qid, lock=True)
        if latest is None or latest.get("status") != "open" or latest.get("answered_by") not in (None, "simulator"):
            return {"skipped": "вопрос уже получил ответ"}
        await repo.update_question(qid, answer_text=text, answered_by="simulator", status="parsing")
        await repo.enqueue("hotelier_answer", {"question_id": qid}, key, PRIORITY_INTERACTIVE)
    return {"answer": text, "mode": mode}
