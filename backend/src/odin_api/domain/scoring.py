"""Скоринг выдачи: совпадение × уверенность.

score = Σ wᵢ·creditᵢ / Σ wᵢ ∈ [0, 1]:
- must: w = 1; nice: w = NICE_WEIGHT (мягкий бонус);
- match: credit = уверенность (stale — × STALE_FACTOR);
- unknown: credit = 0 — это штраф относительно совпавших, а не исключение;
- conflict: как unknown, но вес условия × CONFLICT_WEIGHT (штраф мягче — часть источников «за»);
- mismatch — credit = 0; только явно hard-условия исключают отель.
- основной порядок: количество совпадений, независимые подтверждения, важность, score.
- альтернативы («бассейн или завтрак», одинаковый Condition.group) — одно условие с лучшим вкладом из группы;
- даты поездки: сезонный признак (details.months) вне месяцев поездки — mismatch, частично — уверенность × доля.
Признак фасада/этажа: лучший юнит отеля; несколько обязательных условий фасада — на одной стороне (same_side).
"""

from odin_api.domain.labels import unit_label
from odin_api.domain.models import (
    Candidate,
    Condition,
    Match,
    MatchStatus,
    ParsedQuery,
    Ranked,
    Scalar,
    UnitFilter,
    UnitValue,
)
from odin_api.domain.ranking_rules import condition_groups, group_status, hard_allowed, importance, verified
from odin_api.domain.rooms import room_summary
from odin_api.domain.same_side import same_side
from odin_api.domain.trip import Trip, for_trip, season_share
from odin_api.domain.unit_fit import unit_fit

NICE_WEIGHT = 0.5
CONFLICT_WEIGHT = 0.5
STALE_FACTOR = 0.7
_RANK: dict[MatchStatus, int] = {"match": 3, "conflict": 2, "unknown": 1, "mismatch": 0}


def _is_number(x: Scalar) -> bool:
    return isinstance(x, int | float) and not isinstance(x, bool)


def _eq(a: Scalar, b: Scalar) -> bool | None:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b if isinstance(a, bool) and isinstance(b, bool) else None
    if _is_number(a) and _is_number(b):
        return float(a) == float(b)  # type: ignore[arg-type]
    if isinstance(a, str) and isinstance(b, str):
        return a.casefold() == b.casefold()
    return None


def compare(cond: Condition, actual: Scalar) -> bool | None:
    """True/False — выполнено/нет; None — несравнимо (значит неизвестно)."""
    if cond.op in ("eq", "neq"):
        same = _eq(actual, cond.value)
        return same if same is None or cond.op == "eq" else not same
    if cond.op == "in":
        options = cond.values or ([str(cond.value)] if cond.value is not None else [])
        wanted = {v.casefold() for v in options}
        return str(actual).casefold() in wanted if isinstance(actual, str | int | float) else None
    if not (_is_number(actual) and _is_number(cond.value)):
        return None
    if cond.op == "lte":
        return float(actual) <= float(cond.value)  # type: ignore[arg-type]
    return float(actual) >= float(cond.value)  # type: ignore[arg-type]


def _beyond(cond: Condition, radius: Scalar) -> bool | None:
    """Признак с if_none: значение — радиус поиска, на деле «дальше»: lte не выполнен, gte — если порог ≤ радиуса."""
    if not (_is_number(radius) and _is_number(cond.value)):
        return None
    if cond.op == "lte":
        return False
    return True if cond.op == "gte" and float(cond.value) <= float(radius) else None  # type: ignore[arg-type]


def evaluate(cond: Condition, value: UnitValue) -> MatchStatus:
    if value.status == "stale" or (
        value.status == "unknown" and value.details.get("verification_status") != "hotelier_attested"
    ):
        return "unknown"
    actual = value.details.get(cond.detail) if cond.detail else value.value
    beyond = not cond.detail and value.details.get("beyond_radius") is True
    ok = _beyond(cond, actual) if beyond else compare(cond, actual) if actual is not None else None
    if value.status == "conflict":
        return "conflict"
    if ok is None:
        return "unknown"
    return "match" if ok else "mismatch"


def _wants_positive(cond: Condition) -> bool:
    return cond.detail is None and ((cond.op == "eq" and cond.value is True) or cond.op == "gte")


def _to_match(
    cond: Condition, required: bool, value: UnitValue, floor: int | None = None, trip: Trip | None = None
) -> Match:
    status = evaluate(cond, value)
    details = value.details if floor is None else {**value.details, "from_floor": floor}  # «с 5-го», раз просили с 5-го
    conf = value.confidence * (STALE_FACTOR if value.status == "stale" else 1.0)
    share = season_share(value.details, trip) if trip and status == "match" and _wants_positive(cond) else None
    shown = value.details
    if share is not None:  # сезонный признак: учитываем месяц поездки
        status, conf = ("mismatch" if share == 0 else status), conf * share
        shown = {**value.details, "trip_months": list(trip.months()) if trip else [], "season_share": round(share, 2)}
    return Match(
        feature_code=cond.feature_code,
        status=status,
        required=required,
        confidence=round(min(max(conf, 0.0), 1.0), 4),
        value=value.value,
        details={**shown, "knowledge_status": value.status} if value.status == "stale" else shown,
        unit_id=value.unit_id,
        unit_label=unit_label(value.level, value.label, details),
        observation_ids=value.observation_ids,
    )


def best_match(
    cond: Condition,
    required: bool,
    values: list[UnitValue],
    unit_filter: UnitFilter | None = None,
    trip: Trip | None = None,
) -> Match:
    """Лучший юнит: match > conflict > unknown > mismatch, затем уверенность, затем подпись.

    unit_filter (этаж, сторона света) сужает юниты уровня фасада; если значения есть, а подходящего юнита нет —
    mismatch: у отеля нет такой стороны или этажа, где условие вообще могло бы выполниться."""
    own = [for_trip(v, trip) for v in values if v.feature_code == cond.feature_code]
    fits = [(v, unit_fit(v, unit_filter)) for v in own]
    options = [_to_match(cond, required, v, f[1], trip) for v, f in fits if f[0]]
    if not options:
        return Match(feature_code=cond.feature_code, status="mismatch" if own else "unknown", required=required)
    return min(options, key=lambda m: (-_RANK[m.status], -m.confidence, m.unit_label or "", m.unit_id or ""))


def _credit(m: Match) -> tuple[float, float]:
    """(вклад в числитель, вес в знаменателе)."""
    weight = 1.0 if m.required else NICE_WEIGHT
    if m.status == "match":
        return weight * (
            m.details.get("attestation_confidence", 0)
            if m.details.get("verification_status") == "hotelier_attested"
            else m.confidence
        ), weight
    if m.status == "conflict":
        return 0.0, weight * CONFLICT_WEIGHT
    return 0.0, weight


def _group_indexes(pairs: list[tuple[Condition, bool]]) -> list[list[int]]:
    """Индексы условий по группам-альтернативам («или»); условие без группы — группа из одного."""
    groups: dict[tuple[str, bool] | int, list[int]] = {}
    for i, (c, req) in enumerate(pairs):
        groups.setdefault((c.group, req) if c.group else i, []).append(i)
    return list(groups.values())


def score_candidate(cand: Candidate, query: ParsedQuery, trip: Trip | None = None) -> Ranked | None:
    """None — достоверно нарушено явно жёсткое условие; обычное must даёт вес, а не фильтр."""
    pairs = query.conditions()
    matches = tuple(best_match(c, req, list(cand.values), query.unit_filter, trip) for c, req in pairs)
    matches = same_side(
        pairs, matches, cand.values, query.unit_filter, lambda c, r, vs, uf: best_match(c, r, vs, uf, trip)
    )
    groups = condition_groups(query)
    if not hard_allowed(query, matches, allow_unknown=True):
        return None
    parts = []
    for branches in groups:
        branch = max(
            branches,
            key=lambda branch: (
                all(matches[i].status == "match" for i in branch),
                min(_credit(matches[i])[0] for i in branch),
            ),
        )
        parts.append((min(_credit(matches[i])[0] for i in branch), _credit(matches[branch[0]])[1]))
    total = sum(w for _, w in parts) + len(query.unmapped)
    score = sum(c for c, _ in parts) / total if total else 0.0
    return Ranked(
        cand.hotel_id,
        cand.name,
        round(score, 4),
        matches,
        sum(group_status(g, matches) == "match" for g in groups),
        len(groups) + len(set(query.unmapped)),
        sum(verified(g, matches) for g in groups),
        room_summary(pairs, cand.rooms, lambda c, v: evaluate(c, for_trip(v, trip))),
    )


def margin(query: ParsedQuery, ranked: Ranked) -> float:
    """Запас по числовым порогам (lte/gte): при равном скоре ближе к пляжу/зарядке — выше."""
    total = 0.0
    for (cond, _), m in zip(query.conditions(), ranked.matches, strict=True):
        numeric = _is_number(m.value) and _is_number(cond.value) and not m.details.get("beyond_radius")
        if m.status == "match" and cond.op in ("lte", "gte") and cond.detail is None and numeric:
            slack = float(cond.value) - float(m.value)  # type: ignore[arg-type]
            total += (slack if cond.op == "lte" else -slack) / max(abs(float(cond.value)), 1.0)  # type: ignore[arg-type]
    return total


def legacy_rank(candidates: list[Candidate], query: ParsedQuery, limit: int, trip: Trip | None = None) -> list[Ranked]:
    scored = [r for c in candidates if (r := score_candidate(c, query, trip)) is not None]
    groups = _group_indexes(query.conditions())
    scored = [
        r
        for r in scored
        if not any(r.matches[g[0]].required and all(r.matches[i].status == "mismatch" for i in g) for g in groups)
    ]
    scored.sort(key=lambda r: (-r.score, -margin(query, r), r.name.casefold(), r.hotel_id))
    return scored[:limit]


def confirmed(query: ParsedQuery, ranked: Ranked) -> bool:
    return not query.unmapped and all(group_status(g, ranked.matches) == "match" for g in condition_groups(query))


def partition_rank(
    candidates: list[Candidate], query: ParsedQuery, limit: int = 15, trip: Trip | None = None
) -> tuple[list[Ranked], list[Ranked]]:
    scored = [r for c in candidates if (r := score_candidate(c, query, trip)) is not None]
    scored.sort(
        key=lambda r: (
            -r.matched_count,
            -r.independently_verified_count,
            -importance(query, r.matches),
            -r.score,
            -margin(query, r),
            r.name.casefold(),
            r.hotel_id,
        )
    )
    cap = min(max(limit, 0), 15)
    main = [r for r in scored if (r.matched_count > 0 or r.total_conditions == 0) and hard_allowed(query, r.matches)]
    pending = [
        r
        for r in scored
        if r not in main
        and (query.unmapped or any(group_status(g, r.matches) == "unknown" for g in condition_groups(query)))
    ]
    return main[:cap], pending[:cap]


def rank(candidates: list[Candidate], query: ParsedQuery, limit: int = 15, trip: Trip | None = None) -> list[Ranked]:
    return partition_rank(candidates, query, limit, trip)[0]
