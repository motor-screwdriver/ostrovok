"""One user condition: conjunction within a feature, alternatives within an OR group."""

import re

from odin_api.domain.models import Match, ParsedQuery

Groups = list[list[list[int]]]


def condition_groups(query: ParsedQuery) -> Groups:
    groups: dict[tuple[str, bool], dict[str, list[int]]] = {}
    seen = set()
    for index, (condition, required) in enumerate(query.conditions()):
        if condition.key() in seen:
            continue
        seen.add(condition.key())
        key = ("or:" + condition.group if condition.group else "feature:" + condition.feature_code, required)
        groups.setdefault(key, {}).setdefault(condition.feature_code, []).append(index)
    return [list(branches.values()) for branches in groups.values()]


def group_status(branches: list[list[int]], matches: tuple[Match, ...]) -> str:
    if any(all(matches[i].status == "match" for i in branch) for branch in branches):
        return "match"
    if all(any(matches[i].status == "mismatch" for i in branch) for branch in branches):
        return "mismatch"
    return "unknown"


def verified(branches: list[list[int]], matches: tuple[Match, ...]) -> bool:
    return any(
        all(
            matches[i].status == "match" and matches[i].details.get("verification_status") != "hotelier_attested"
            for i in branch
        )
        for branch in branches
    )


def hard_allowed(query: ParsedQuery, matches: tuple[Match, ...], *, allow_unknown: bool = False) -> bool:
    conditions = query.conditions()
    for branches in condition_groups(query):
        if any(conditions[i][0].hard for branch in branches for i in branch):
            status = group_status(branches, matches)
            if status == "mismatch" or (status != "match" and not allow_unknown):
                return False
    return allow_unknown or not any(re.search(r"\b(?:строго|только|обязательно)\b", u) for u in query.unmapped)


def importance(query: ParsedQuery, matches: tuple[Match, ...]) -> float:
    return sum(
        (1.0 if matches[g[0][0]].required else 0.5)
        for g in condition_groups(query)
        if group_status(g, matches) == "match"
    )
