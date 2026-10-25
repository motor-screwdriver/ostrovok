"""Explicit hard requirements and catalogue-driven detail qualifiers."""

from odin_api.domain.models import CatalogEntry, Condition, ParsedQuery
from odin_api.domain.qu_text import Hit, Token, tokenize

HARD_MARKERS = {"строго", "только", "обязательно"}
_BOUNDARIES = {"и", "но", "а", "чтобы"}


def _clauses(tokens: list[Token]) -> list[list[int]]:
    parts: list[list[int]] = [[]]
    for index, token in enumerate(tokens):
        if token.kind == "sep" or token.text in _BOUNDARIES:
            parts.append([])
        else:
            parts[-1].append(index)
    return [p for p in parts if p]


def attach_hard(query: ParsedQuery, text: str) -> ParsedQuery:
    tokens = tokenize(text)
    clauses = _clauses(tokens)
    hard = [p for p in clauses if any(tokens[i].text in HARD_MARKERS for i in p)]

    def mark(condition: Condition) -> Condition:
        terms = {t.stem for t in tokenize(condition.source_text or "") if t.kind == "word"}
        is_hard = any(terms and terms <= {tokens[i].stem for i in p} for p in hard)
        return condition.model_copy(update={"hard": condition.hard or is_hard})

    return query.model_copy(update={"must": [mark(c) for c in query.must], "nice": [mark(c) for c in query.nice]})


def inclusion_qualifiers(tokens: list[Token], hits: list[Hit], consumed: set[int]) -> None:
    for hit in hits:
        if (
            not isinstance(hit.target, CatalogEntry)
            or "included" not in hit.target.detail_keys
        ):
            continue
        clause = next((p for p in _clauses(tokens) if hit.positions[0] in p), [])
        for index in clause:
            if not tokens[index].text.startswith("включ"):
                continue
            negative = index > 0 and tokens[index - 1].text == "не"
            hit.extra.append(
                Condition(
                    feature_code=hit.target.code,
                    op="eq",
                    value=not negative,
                    detail="included",
                    source_text=" ".join(tokens[i].text for i in clause),
                )
            )
            consumed.add(index)
            if negative:
                consumed.add(index - 1)
