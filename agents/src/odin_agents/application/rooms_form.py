"""Форма «номера по сторонам» из кабинета отельера: все стороны здания разом, без вопросов по одной.

Каждая заполненная сторона — то же, что ответ на вопрос rooms_facing: наблюдение отельера на фасаде, юниты-номера
и наследование известных значений фасада (room_sync). Пустая сторона пропускается: прежние номера не удаляются.
"""

import hashlib
import re
from typing import Any

from odin_agents.application.collect_jobs import enqueue_verify
from odin_agents.application.context import Ctx
from odin_agents.application.hotelier_jobs import hotelier_obs
from odin_agents.application.ports import DeadLetter, Job, Repo, Unit
from odin_agents.application.room_sync import inherit_facade_values

CODE = "rooms_facing"
MAX_SIDE_ROOMS = 300  # больше на одну сторону — скорее опечатка в диапазоне («101–1010»), чем отель
_PART = re.compile(r"^(\d{1,4})(?:\s*[-–—]\s*(\d{1,4}))?$")


def parse_rooms(text: str) -> tuple[list[str], str]:
    """«501-510, 601–612; 701» → (номера по порядку, нормализованная строка «501–510, 601–612, 701»).

    Непонятная часть или слишком много номеров — ([], "")."""
    rooms: list[str] = []
    norm: list[str] = []
    for part in filter(None, (p.strip() for p in re.split(r"[,;\n]+", text or ""))):
        m = _PART.match(part)
        if not m:
            return [], ""
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if b < a:
            return [], ""
        rooms += [str(n) for n in range(a, b + 1)]
        norm.append(f"{a}–{b}" if b > a else str(a))
    rooms = list(dict.fromkeys(rooms))
    return (rooms, ", ".join(norm)) if len(rooms) <= MAX_SIDE_ROOMS else ([], "")


async def _side(ctx: Ctx, repo: Repo, facade: Unit, text: str, job_id: str) -> dict[str, Any]:
    rooms, norm = parse_rooms(text)
    if not rooms:
        return {"facade_side": facade.facade_side, "rooms_added": 0, "skipped": "не понял диапазон номеров"}
    spec = await repo.get_spec(CODE)
    if spec is None:
        raise DeadLetter(f"нет признака {CODE} в каталоге")
    digest = hashlib.sha256(norm.encode()).hexdigest()[:16]
    evidence = {"quote": text.strip(), "answered_by": "hotelier", "via": "rooms_form"}
    obs = hotelier_obs(ctx, spec, facade.id, norm, details={"rooms": norm}, key=f"rooms_form:{facade.id}:{digest}",
                       evidence=evidence)  # fmt: skip
    await repo.insert_observation(obs)
    added = await repo.add_room_units(facade.hotel_id, facade.facade_side, rooms)
    await enqueue_verify(repo, facade.id, CODE)
    derived = await inherit_facade_values(ctx, repo, facade, f"rooms_form:{job_id}")
    return {"facade_side": facade.facade_side, "rooms": norm, "rooms_added": added, "room_obs": derived}


async def handle_rooms_form(ctx: Ctx, job: Job) -> dict[str, Any]:
    p = job.payload
    async with ctx.uow() as repo:
        units = await repo.hotel_units(p["hotel_id"])
        facades = {u.facade_side: u for u in units if u.level == "facade" and u.facade_side}
        results = [
            await _side(ctx, repo, facades[s["facade_side"]], str(s.get("rooms") or ""), str(job.id))
            for s in p.get("sides", [])
            if s.get("facade_side") in facades and str(s.get("rooms") or "").strip()
        ]
    return {"sides": results, "rooms_added": sum(r["rooms_added"] for r in results)}
