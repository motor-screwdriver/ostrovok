"""Query Understanding без LLM: правила по `query.synonyms_ru` каталога и названиям районов.

Алгоритм: токены → совпадения синонимов (длинные раньше, со стеммингом и опечатками) → отрицания
(«не», «без» перед синонимом) → «желательно» делает условия клаузы nice → числа с единицами
(qu_numbers) → остаток по фрагментам между запятыми/«и»/«чтобы»/«с» → unmapped (qu_rest).
"""

from dataclasses import dataclass

from odin_api.domain.models import CatalogEntry, Condition, District, Op, ParsedQuery
from odin_api.domain.qu_numbers import apply_numbers
from odin_api.domain.qu_or import group_hit_conditions
from odin_api.domain.qu_rest import leftover_fragments
from odin_api.domain.qu_semantic import consume_semantic_context, equivalent_clauses, semantic_hits
from odin_api.domain.qu_text import (
    LATIN,
    Hit,
    Token,
    colloquial_matches,
    stem,
    tokenize,
    translit,
    within_one_substitution,
)
from odin_api.domain.qu_unit import extract_unit_filter
from odin_api.domain.query_intent import HARD_MARKERS, attach_hard, inclusion_qualifiers

STOP = frozenset(
    [
        "в",
        "во",
        "на",
        "с",
        "со",
        "у",
        "от",
        "до",
        "к",
        "ко",
        "по",
        "из",
        "за",
        "для",
        "и",
        "а",
        "но",
        "же",
        "тоже",
        "бы",
        "чтобы",
        "около",
        "при",
        "о",
        "об",
        "можно",
        "было",
        "the",
        "a",
        "an",
        "with",
        "to",
        "of",
        "in",
        "at",
        "for",
        "and",
    ]
)
NEGATIONS = frozenset(["не", "без", "нет", "no", "not", "without"])
NICE_STEMS = frozenset(
    stem(w)
    for w in ["желательно", "необязательно", "неплохо", "идеале", "возможности", "лучше", "nice", "prefer", "ideally"]
)
_INVERT: dict[Op, Op] = {"eq": "neq", "neq": "eq", "lte": "gte", "gte": "lte", "in": "neq"}


@dataclass(frozen=True)
class Pattern:
    tokens: tuple[Token, ...]
    target: CatalogEntry | District
    has_negation: bool
    prefix: tuple[Token, ...] = ()


def _content(tokens: list[Token]) -> tuple[Token, ...]:
    return tuple(t for t in tokens if t.kind == "word" and t.text not in STOP)


def build_patterns(catalog: list[CatalogEntry], districts: list[District]) -> list[Pattern]:
    out = []
    for entry in catalog:
        for phrase in sorted({*entry.synonyms, entry.title}):
            raw = tokenize(phrase)
            toks = _content(raw)
            if toks:
                prefix = tuple(raw[: raw.index(toks[0])]) if len(toks) == 1 and entry.value_type == "boolean" else ()
                out.append(Pattern(toks, entry, toks[0].text in NEGATIONS, prefix))
    for d in districts:
        for name in (d.name, *d.aliases):
            toks = _content(tokenize(name))
            if toks:
                out.append(Pattern(toks, d, False))
    return sorted(out, key=lambda p: (-len(p.tokens), not p.has_negation))  # «без стройки» раньше «стройка рядом»


def _clauses(tokens: list[Token]) -> list[int]:
    out, n = [], 0
    for t in tokens:
        n += t.kind == "sep"
        out.append(n)
    return out


def _window_ok(tokens: list[Token], window: list[int], pattern: Pattern, consumed: set[int]) -> bool:
    if pattern.prefix:
        start = window[0] - len(pattern.prefix)
        if start < 0 or tuple(tokens[start : window[0]]) != pattern.prefix:
            return False
    if any(p in consumed for p in window):
        return False
    if any(tokens[j].kind == "sep" for j in range(window[0], window[-1])):
        return False
    return all(
        tokens[p].matches(pt)
        or (
            len(pattern.tokens) > 1
            and min(len(tokens[p].text), len(pt.text)) >= 5
            and within_one_substitution(tokens[p].text, pt.text)
        )
        for p, pt in zip(window, pattern.tokens, strict=True)
    )


def _negation_before(tokens: list[Token], content: list[int], k: int, consumed: set[int]) -> int | None:
    if k == 0:
        return None
    prev = content[k - 1]
    between_sep = any(tokens[j].kind == "sep" for j in range(prev, content[k]))
    if tokens[prev].text in NEGATIONS and prev not in consumed and not between_sep:
        return prev
    return None


def find_hits(tokens: list[Token], patterns: list[Pattern], consumed: set[int]) -> list[Hit]:
    content = [i for i, t in enumerate(tokens) if t.kind == "word" and t.text not in STOP]
    clauses, hits = _clauses(tokens), []
    for pattern in patterns:
        size = len(pattern.tokens)
        for k in range(len(content) - size + 1):
            window = content[k : k + size]
            if not _window_ok(tokens, window, pattern, consumed):
                continue
            neg = None if pattern.has_negation else _negation_before(tokens, content, k, consumed)
            positions = ([neg] if neg is not None else []) + window
            consumed.update(positions)
            hits.append(Hit(pattern.target, positions, neg is not None, clauses[window[0]]))
    hits.extend(_colloquial_hits(tokens, content, patterns, consumed, clauses))
    return sorted(hits, key=lambda h: h.positions[0])


def _colloquial_hits(
    tokens: list[Token], content: list[int], patterns: list[Pattern], consumed: set[int], clauses: list[int]
) -> list[Hit]:
    """Разговорная форма допустима, только когда для окна есть ровно один объект каталога."""
    candidates: dict[tuple[int, ...], set[CatalogEntry | District]] = {}
    for pattern in patterns:
        size = len(pattern.tokens)
        for k in range(len(content) - size + 1):
            window = content[k : k + size]
            if not _colloquial_window_ok(tokens, window, pattern, consumed):
                continue
            candidates.setdefault(tuple(window), set()).add(pattern.target)
    hits = []
    for positions, targets in sorted(candidates.items()):
        if len(targets) != 1 or any(i in consumed for i in positions):
            continue
        target = next(iter(targets))
        consumed.update(positions)
        hits.append(Hit(target, list(positions), False, clauses[positions[0]]))
    return hits


def _colloquial_window_ok(tokens: list[Token], window: list[int], pattern: Pattern, consumed: set[int]) -> bool:
    if pattern.prefix:
        start = window[0] - len(pattern.prefix)
        if start < 0 or tuple(tokens[start : window[0]]) != pattern.prefix:
            return False
    if any(p in consumed for p in window) or any(tokens[j].kind == "sep" for j in range(window[0], window[-1])):
        return False
    matched = [colloquial_matches(tokens[p], pt) for p, pt in zip(window, pattern.tokens, strict=True)]
    matches = (
        tokens[position].matches(pattern_token) or special
        for position, pattern_token, special in zip(window, pattern.tokens, matched, strict=True)
    )
    return any(matched) and all(matches)


def _is_nice_marker(tokens: list[Token], i: int) -> bool:
    nxt = tokens[i + 1].text if i + 1 < len(tokens) else ""
    return tokens[i].stem in NICE_STEMS or (tokens[i].stem == "хорош" and nxt == "бы")  # «хорошо бы»


def _mark_nice(tokens: list[Token], hits: list[Hit], consumed: set[int]) -> None:
    clauses = _clauses(tokens)
    markers = [i for i, t in enumerate(tokens) if t.kind == "word" and _is_nice_marker(tokens, i)]
    consumed.update(markers)
    for h in hits:
        h.nice = any(
            clauses[i] == h.clause
            and (
                i < h.positions[0]
                or not any(
                    t.kind == "sep" or t.text in {"и", "но", "или", "and", "or"}
                    for t in tokens[h.positions[-1] + 1 : i]
                )
            )
            for i in markers
        )


def base_condition(hit: Hit, tokens: list[Token]) -> Condition:
    entry = hit.target
    assert isinstance(entry, CatalogEntry)
    op, value = entry.default_op, entry.default_value
    if hit.negated:
        if isinstance(value, bool) and op == "eq" and entry.negation_op is None:
            value = not value
        else:
            op = entry.negation_op or _INVERT[op]
    text = " ".join(tokens[p].text for p in range(hit.positions[0], hit.positions[-1] + 1))
    return Condition(feature_code=entry.code, op=op, value=value, source_text=text)


def _assemble(hits: list[Hit], conditions: dict[int, Condition | None]) -> tuple[list[Condition], list[Condition]]:
    must: list[Condition] = []
    nice: list[Condition] = []
    seen: set[tuple[str, str, str | None, str]] = set()
    for i, h in enumerate(hits):
        if not isinstance(h.target, CatalogEntry):
            continue
        for c in [conditions.get(i), *h.extra]:
            if c is None or c.key() in seen:
                continue
            seen.add(c.key())
            (nice if h.nice else must).append(c)
    return must, nice


def parse_rules(text: str, catalog: list[CatalogEntry], districts: list[District]) -> ParsedQuery:
    """Разбор по русским синонимам; латиницу разбираем и как есть (sea view), и транслитом (tikhiy)."""
    parsed = _parse(text, catalog, districts)
    if not LATIN.search(text.lower()):
        return parsed
    variants = [
        parsed,
        _parse(translit(text), catalog, districts),
        _parse(_translit_unmatched(text, catalog, districts), catalog, districts),
    ]
    return max(variants, key=_quality)


def _translit_unmatched(text: str, catalog: list[CatalogEntry], districts: list[District]) -> str:
    """Транслитерирует только латиницу, которую не объясняет каталог («tikhiy» + «sea view»)."""
    tokens = tokenize(text)
    consumed: set[int] = set()
    find_hits(tokens, build_patterns(catalog, districts), consumed)
    words = [
        token.text if i in consumed or not LATIN.search(token.text) else translit(token.text)
        for i, token in enumerate(tokens)
    ]
    return " ".join(words)


def _quality(parsed: ParsedQuery) -> tuple[int, int, int]:
    return (len(parsed.must) + len(parsed.nice), int(parsed.location is not None), -len(parsed.unmapped))


def _parse(text: str, catalog: list[CatalogEntry], districts: list[District]) -> ParsedQuery:
    tokens = tokenize(text)
    hits: list[Hit] = []
    consumed: set[int] = set()
    consumed.update(i for i, t in enumerate(tokens) if t.text in HARD_MARKERS)
    clauses = _clauses(tokens)
    for positions, entry in equivalent_clauses(tokens, catalog):
        if any(i in consumed for i in positions):
            continue
        consumed.update(positions)
        hits.append(Hit(entry, positions, False, clauses[positions[0]]))
    hits.extend(find_hits(tokens, build_patterns(catalog, districts), consumed))
    # Геометрические ограничения принадлежат юниту, а не тексту признака:
    # резервируем их до семантического поиска по описаниям каталога.
    unit_filter, used = extract_unit_filter(tokens, consumed)
    consumed.update(used)
    hits.extend(semantic_hits(tokens, catalog, consumed, hits))
    hits.sort(key=lambda h: h.positions[0])
    _mark_nice(tokens, hits, consumed)
    location = next((h.target.code for h in hits if isinstance(h.target, District)), None)
    conditions: dict[int, Condition | None] = {
        i: base_condition(h, tokens) for i, h in enumerate(hits) if isinstance(h.target, CatalogEntry)
    }
    inclusion_qualifiers(tokens, hits, consumed)
    apply_numbers(tokens, hits, conditions, consumed)
    consume_semantic_context(tokens, hits, consumed)
    group_hit_conditions(tokens, hits, conditions)
    must, nice = _assemble(hits, conditions)
    unmapped = leftover_fragments(tokens, consumed, STOP)
    return attach_hard(
        ParsedQuery(
            must=must, nice=nice, location=location, unmapped=unmapped, unit_filter=unit_filter, parsed_by="rules"
        ),
        text,
    )
