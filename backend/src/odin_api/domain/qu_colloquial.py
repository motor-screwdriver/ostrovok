"""Неоднозначные разговорные формы слов в синонимах каталога."""

from collections.abc import Sequence
from typing import Protocol

from odin_api.domain.models import CatalogEntry, District
from odin_api.domain.qu_text import Hit, Token, colloquial_matches


class PatternLike(Protocol):
    @property
    def tokens(self) -> tuple[Token, ...]: ...

    @property
    def target(self) -> CatalogEntry | District: ...

    @property
    def prefix(self) -> tuple[Token, ...]: ...


def colloquial_hits(
    tokens: list[Token], content: list[int], patterns: Sequence[PatternLike], consumed: set[int], clauses: list[int]
) -> list[Hit]:
    """Разговорная форма допустима, только когда для окна есть ровно один объект каталога."""
    candidates: dict[tuple[int, ...], set[CatalogEntry | District]] = {}
    for pattern in patterns:
        for window in _windows(content, len(pattern.tokens)):
            if _window_ok(tokens, window, pattern, consumed):
                candidates.setdefault(tuple(window), set()).add(pattern.target)
    return _unique_hits(candidates, consumed, clauses)


def _windows(content: list[int], size: int) -> list[list[int]]:
    return [content[i : i + size] for i in range(len(content) - size + 1)]


def _window_ok(tokens: list[Token], window: list[int], pattern: PatternLike, consumed: set[int]) -> bool:
    if pattern.prefix:
        start = window[0] - len(pattern.prefix)
        if start < 0 or tuple(tokens[start : window[0]]) != pattern.prefix:
            return False
    if any(p in consumed for p in window) or any(tokens[j].kind == "sep" for j in range(window[0], window[-1])):
        return False
    special = [colloquial_matches(tokens[p], term) for p, term in zip(window, pattern.tokens, strict=True)]
    return any(special) and all(
        tokens[position].matches(term) or match
        for position, term, match in zip(window, pattern.tokens, special, strict=True)
    )


def _unique_hits(
    candidates: dict[tuple[int, ...], set[CatalogEntry | District]], consumed: set[int], clauses: list[int]
) -> list[Hit]:
    hits: list[Hit] = []
    for positions, targets in sorted(candidates.items()):
        if len(targets) != 1 or any(i in consumed for i in positions):
            continue
        target = next(iter(targets))
        consumed.update(positions)
        hits.append(Hit(target, list(positions), False, clauses[positions[0]]))
    return hits
