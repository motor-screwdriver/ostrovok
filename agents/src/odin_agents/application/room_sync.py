"""Сверка «номера ↔ вычисленный вид»: известные значения фасада наследуют номера, которые на него выходят.

Номер ниже этажа, с которого виден вид фасада (details.from_floor), получает false (domain.rooms.room_value)."""

from odin_common.catalog import FeatureSpec

from odin_agents.application.collect_jobs import enqueue_verify
from odin_agents.application.context import Ctx
from odin_agents.application.ports import CurrentValue, NewObs, Repo, Unit
from odin_agents.domain.rooms import room_floor, room_value
from odin_agents.domain.trust import confidence

SOURCE, METHOD = "rooms_facing", "composite"


def _room_obs(ctx: Ctx, spec: FeatureSpec, room: Unit, facade: Unit, cur: CurrentValue, qid: str) -> NewObs:  # noqa: PLR0917
    now = ctx.clock.now()
    value, details = room_value(cur.value, cur.details, room_floor(room.label))
    evidence = {
        "derived_from": {"unit_id": facade.id, "version": cur.version, "observation_ids": cur.observation_ids},
        "rooms_facing_question_id": qid,
    }
    return NewObs(
        unit_id=room.id,
        feature_code=spec.code,
        value=value,
        details=details,
        source=SOURCE,
        source_version=f"facade-v{cur.version}",
        method=METHOD,
        confidence=confidence(ctx.trust, SOURCE, METHOD, now, now, spec.ttl_days),
        observed_at=now,
        idempotency_key=f"rooms:{room.id}:{spec.code}:{facade.id}:v{cur.version}",
        evidence=evidence,
    )


async def inherit_facade_values(ctx: Ctx, repo: Repo, facade: Unit, qid: str) -> int:
    """Для каждого признака уровня facade с итогом known на фасаде — производное наблюдение на каждый номер
    этого фасада (то же значение) и verify номера. Идемпотентно: ключ включает версию значения фасада."""
    units = await repo.hotel_units(facade.hotel_id)
    rooms = [u for u in units if u.level == "room" and u.facade_side == facade.facade_side]
    if not rooms:
        return 0
    written = 0
    for spec in await repo.list_specs():
        if spec.level != "facade" or spec.code == SOURCE:
            continue
        cur = await repo.get_value(facade.id, spec.code)
        if cur is None or cur.status != "known" or cur.value is None:
            continue
        for room in rooms:
            if await repo.insert_observation(_room_obs(ctx, spec, room, facade, cur, qid)):
                written += 1
                await enqueue_verify(repo, room.id, spec.code)
    return written
