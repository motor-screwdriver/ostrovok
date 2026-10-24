"""Альтернативы в запросе: «бассейн или завтрак» — группа условий, достаточно любого (Condition.group)."""

from itertools import pairwise

from odin_api.domain.models import CatalogEntry, Condition, ParsedQuery
from odin_api.domain.qu_text import Hit, Token, tokenize

OR_WORDS = frozenset(["или", "либо", "or"])
_GLUE = frozenset(["в", "во", "на", "с", "со", "у", "для", "бы", "the", "a", "with", "in", "at", "for"])


def or_pairs(tokens: list[Token], spans: list[tuple[int, int] | None]) -> list[tuple[int, int]]:
    """Пары индексов условий, между которыми только «или»/«либо» (и предлоги); span = (первый, последний токен)."""
    found = [(i, s) for i, s in enumerate(spans) if s is not None]
    pairs = []
    for (i, a), (j, b) in pairwise(found):
        between = tokens[a[1] + 1 : b[0]]
        words = [t.text for t in between if t.kind == "word" and t.text not in _GLUE]
        if len(words) == 1 and words[0] in OR_WORDS and all(t.kind == "word" for t in between):
            pairs.append((i, j))
    return pairs


def assign_groups(conditions: list[Condition], pairs: list[tuple[int, int]]) -> list[Condition]:
    """Цепочка «A или B или C» — одна группа. Id группы: or1, or2 ... по порядку появления."""
    parent = list(range(len(conditions)))

    def root(x: int) -> int:
        while parent[x] != x:
            x = parent[x]
        return x

    for i, j in pairs:
        parent[root(j)] = root(i)
    roots = [root(i) for i in range(len(conditions))]
    names: dict[int, str] = {}
    return [
        c if roots.count(r) == 1 else c.model_copy(update={"group": names.setdefault(r, f"or{len(names) + 1}")})
        for c, r in zip(conditions, roots, strict=True)
    ]


def group_hit_conditions(tokens: list[Token], hits: list[Hit], conditions: dict[int, Condition | None]) -> None:
    """Правила: «бассейн или завтрак» — условия соседних попаданий (одного вида must/nice) в одну группу."""
    idx = [
        i
        for i, h in enumerate(hits)
        if isinstance(h.target, CatalogEntry) and conditions.get(i) is not None and not h.extra
    ]
    spans: list[tuple[int, int] | None] = [(hits[i].positions[0], hits[i].positions[-1]) for i in idx]
    pairs = [(a, b) for a, b in or_pairs(tokens, spans) if hits[idx[a]].nice == hits[idx[b]].nice]
    grouped = assign_groups([c for i in idx if (c := conditions[i]) is not None], pairs)
    for i, c in zip(idx, grouped, strict=True):
        conditions[i] = c


def _span(tokens: list[Token], source_text: str | None, taken: set[int]) -> tuple[int, int] | None:
    """Где в тексте запроса лежит source_text условия (ответ LLM): по совпадению слов подряд."""
    words = [t.text for t in tokenize(source_text or "") if t.kind == "word"]
    texts = [t.text for t in tokens]
    for start in range(len(texts) - len(words) + 1):
        if words and texts[start : start + len(words)] == words and start not in taken:
            taken.add(start)
            return start, start + len(words) - 1
    return None


def attach_or_groups(parsed: ParsedQuery, tokens: list[Token]) -> ParsedQuery:
    """Для разбора LLM: ищет «или» между фрагментами, из которых взяты соседние условия одного списка."""
    updates: dict[str, list[Condition]] = {}
    taken: set[int] = set()
    for kind in ("must", "nice"):
        conds: list[Condition] = getattr(parsed, kind)
        spans = [_span(tokens, c.source_text, taken) if c.group is None else None for c in conds]
        order = sorted((i for i, s in enumerate(spans) if s), key=lambda i: spans[i][0])  # type: ignore[index]
        by_pos = [spans[i] for i in order]
        pairs = [(order[a], order[b]) for a, b in or_pairs(tokens, by_pos)]
        updates[kind] = assign_groups(conds, pairs) if pairs else conds
    return parsed.model_copy(update=updates)
