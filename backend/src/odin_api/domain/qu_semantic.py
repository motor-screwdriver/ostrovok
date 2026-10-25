"""Reuse a complete catalogue clause only when all its meaningful words are supported.

This is lexical equivalence, not semantic inference: extra conditions remain unmapped.
"""

from odin_api.domain.models import CatalogEntry
from odin_api.domain.qu_text import Token, tokenize

_BOILER = frozenset(
    [
        "есть",
        "ли",
        "в",
        "во",
        "на",
        "отеле",
        "отель",
        "отеля",
        "гостинице",
        "хочу",
        "нужен",
        "можно",
        "для",
        "с",
        "со",
        "наличие",
        "указывает",
    ]
)
_BREAK = frozenset(["и", "или", "либо", "но", "а", "and", "or"])


def equivalent_clauses(tokens: list[Token], catalog: list[CatalogEntry]) -> list[tuple[list[int], CatalogEntry]]:
    clauses: list[list[int]] = [[]]
    for i, token in enumerate(tokens):
        if token.kind == "sep" or token.text in _BREAK:
            clauses.append([])
        else:
            clauses[-1].append(i)
    out = []
    for clause in clauses:
        words = [tokens[i] for i in clause if tokens[i].kind == "word" and tokens[i].text not in _BOILER]
        if any(tokens[i].kind == "num" for i in clause):
            continue
        if len(words) < 4 or any(w.text in {"не", "без", "нет"} for w in words):
            continue
        best = _equivalent(words, catalog)
        if best:
            out.append((clause, best[1]))
    return out


def _equivalent(words: list[Token], catalog: list[CatalogEntry]) -> tuple[int, CatalogEntry] | None:
    best: tuple[int, CatalogEntry] | None = None
    for entry in catalog:
        if entry.value_type != "boolean":
            continue
        title = [t for t in tokenize(entry.title) if t.kind == "word" and t.text not in _BOILER]
        vocab = tokenize(" ".join((entry.title, *entry.synonyms, entry.description)))
        anchors = sum(any(t.matches(w) for w in words) for t in title)
        if anchors < 2 or anchors < len(title) * 0.6:
            continue
        if all(any(w.matches(t) for t in vocab) for w in words) and (best is None or anchors > best[0]):
            best = anchors, entry
    return best
