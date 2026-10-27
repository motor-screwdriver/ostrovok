"""Условия уровня фасада в одном запросе — на одной стороне здания.

«Тихий номер с видом на закат» — это один номер: тишина у юго-восточного фасада и закат у северо-западного его не
дают. Если в запросе два и больше обязательных условий, у которых значения есть только на фасадах, выбирается
сторона, где выполняется больше всего из них (при равенстве — с большей уверенностью), и все такие условия
оцениваются по ней. Тогда объяснение называет один фасад, а отель без общей стороны получает честный mismatch.
"""

from collections.abc import Callable, Sequence

from odin_api.domain.models import Condition, Match, UnitFilter, UnitValue

BestMatch = Callable[[Condition, bool, list[UnitValue], UnitFilter | None], Match]


def _facade_only(code: str, values: Sequence[UnitValue]) -> bool:
    own = [v for v in values if v.feature_code == code]
    return bool(own) and all(v.level == "facade" and v.facade_side for v in own)


def same_side(
    pairs: Sequence[tuple[Condition, bool]],
    matches: tuple[Match, ...],
    values: Sequence[UnitValue],
    unit_filter: UnitFilter | None,
    best_match: BestMatch,
) -> tuple[Match, ...]:
    idx = [i for i, (c, req) in enumerate(pairs) if req and c.group is None and _facade_only(c.feature_code, values)]
    if len(idx) < 2:
        return matches
    best: tuple[tuple[int, float], dict[int, Match]] | None = None
    for side in sorted({v.facade_side for v in values if v.level == "facade" and v.facade_side}):
        on_side = [v for v in values if v.level != "facade" or v.facade_side == side]
        trial = {i: best_match(pairs[i][0], True, on_side, unit_filter) for i in idx}
        key = (sum(m.status == "match" for m in trial.values()), sum(m.confidence for m in trial.values()))
        if best is None or key > best[0]:
            best = (key, trial)
    if best is None:
        return matches
    return tuple(best[1].get(i, m) for i, m in enumerate(matches))
