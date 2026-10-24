"""Выбор разнообразного набора отелей: доля прибрежных + круговой обход районов."""

import hashlib
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Pick:
    key: str
    district: str | None
    coastal: bool  # до моря не дальше порога
    quality: int  # сколько источников подтверждают отель (больше — лучше для демо)


def _order(p: Pick) -> tuple[int, str]:
    return -p.quality, hashlib.sha1(p.key.encode()).hexdigest()  # стабильно между запусками


def round_robin(picks: list[Pick], n: int) -> list[Pick]:
    by_district: dict[str, list[Pick]] = {}
    for p in sorted(picks, key=_order):
        by_district.setdefault(p.district or "?", []).append(p)
    out: list[Pick] = []
    queues = [by_district[d] for d in sorted(by_district)]
    while len(out) < n and any(queues):
        for q in queues:
            if q and len(out) < n:
                out.append(q.pop(0))
    return out


def select_diverse(picks: list[Pick], n: int, coastal_share: float = 0.3) -> list[str]:
    """n отелей: не меньше coastal_share прибрежных (если есть), остальные — поровну по районам."""
    if n <= 0:
        return []
    coastal = round_robin([p for p in picks if p.coastal], math.ceil(n * coastal_share))
    taken = {p.key for p in coastal}
    rest = round_robin([p for p in picks if p.key not in taken], n - len(coastal))
    return [p.key for p in coastal + rest]
