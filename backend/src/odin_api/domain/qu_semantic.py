"""Sparse semantic retrieval over the catalogue and contextual clause coverage.

No vector database: a request is a sparse stem vector, and every FeatureSpec document is another
vector. The catalogue is small, so scoring it in memory is deterministic and cheap.
"""

from collections import Counter
from collections.abc import Iterable
from math import log

from odin_api.domain.models import CatalogEntry
from odin_api.domain.qu_negation import negated_context
from odin_api.domain.qu_text import NEGATIONS, Hit, Token, tokenize

_BOILER = frozenset(
    (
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
        "не",
        "без",
        # Связки задают отношение между объектами, но не называют сам объект.
        # Они не должны в одиночку тянуть к ближайшему признаку каталога — и не должны
        # считаться совпадением («у» из описания круизов + «у порта» = мнимые две опоры).
        "выше",
        "ниже",
        "больше",
        "меньше",
        "рядом",
        "недалеко",
        "поблизости",
        "близко",
        "у",
        "около",
        "возле",
        "к",
        "по",
        "за",
        "от",
        "до",
        "из",
        "при",
    )
)
_BREAK = frozenset(["и", "или", "либо", "но", "а", "and", "or"])


def equivalent_clauses(tokens: list[Token], catalog: list[CatalogEntry]) -> list[tuple[list[int], CatalogEntry]]:
    clauses: list[list[int]] = [[]]
    for i, token in enumerate(tokens):
        if token.kind == "sep" or token.text in _BREAK:
            clauses.append([])
        else:
            clauses[-1].append(i)
    out: list[tuple[list[int], CatalogEntry]] = []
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


def semantic_hits(
    tokens: list[Token], catalog: list[CatalogEntry], consumed: set[int], existing: list[Hit]
) -> list[Hit]:
    """Добавляет один уверенный смысловой кандидат для клаузы без точного попадания."""
    clause_ids = _clause_ids(tokens)
    existing_clauses = {clause_ids[hit.positions[0]] for hit in existing}
    existing_codes = {hit.target.code for hit in existing if isinstance(hit.target, CatalogEntry)}
    clauses: dict[int, list[int]] = {}
    for i, clause_id in enumerate(clause_ids):
        if tokens[i].kind != "sep" and tokens[i].text not in _BREAK:
            clauses.setdefault(clause_id, []).append(i)
    # Признак без query.synonyms намеренно не участвует в свободном поиске
    # (например, внутреннее поле для сбора данных о номерах).
    candidates = [entry for entry in catalog if entry.synonyms]
    docs = {entry.code: _vector(_document(entry)) for entry in candidates}
    if not docs:
        return []
    negation_stems = {entry.code: _negation_stems(entry) for entry in candidates}
    out: list[Hit] = []
    for clause_id, positions in clauses.items():
        if clause_id in existing_clauses:
            continue
        words = [
            i for i in positions if i not in consumed and tokens[i].kind == "word" and tokens[i].text not in _BOILER
        ]
        hit = _semantic_hit(
            tokens, words, candidates=candidates, docs=docs, existing_codes=existing_codes, clause=clause_id,
            negation_stems=negation_stems,
        )
        if hit is not None:
            consumed.update(hit.positions)
            if hit.target.code not in existing_codes:
                out.append(hit)
    return out


def _negation_stems(entry: CatalogEntry) -> frozenset[str]:
    """Основы синонимов-отрицаний («без ночных баров»): признак уже кодирует «нет плохого»,
    и внешнее «не хочу шума от баров» не должно инвертировать его в «шумно»."""
    out: set[str] = set()
    for phrase in entry.synonyms:
        words = [t for t in tokenize(phrase) if t.kind == "word"]
        if words and words[0].text in NEGATIONS:
            out.update(t.stem for t in words[1:])
    return frozenset(out)


def _semantic_hit(
    tokens: list[Token],
    words: list[int],
    *,
    candidates: list[CatalogEntry],
    docs: dict[str, Counter[str]],
    existing_codes: set[str],
    clause: int,
    negation_stems: dict[str, frozenset[str]] | None = None,
) -> Hit | None:
    if not words:
        return None
    query = _vector(tokens[i].stem for i in words)
    scores = _bm25(query, docs)
    ranked = sorted(((scores[entry.code], entry) for entry in candidates), key=lambda pair: pair[0], reverse=True)
    score, entry = ranked[0]
    runner_up = ranked[1][0] if len(ranked) > 1 else 0.0
    matched = [i for i in words if tokens[i].stem in docs[entry.code]]
    if not matched or score - runner_up < 0.2:
        return None
    known = entry.code in existing_codes
    coverage = len(matched) / len(words)
    rare_match = any(sum(tokens[i].stem in vector for vector in docs.values()) <= 2 for i in matched)
    if not _semantic_confident(known, rare_match, coverage, score, len(matched)):
        return None
    baked = bool(negation_stems) and any(tokens[i].stem in negation_stems.get(entry.code, ()) for i in matched)
    negated = negated_context(tokens, min(matched)) and not baked  # «нет шума от баров» уже содержит отрицание
    return None if known else Hit(entry, matched, negated, clause)


def _semantic_confident(known: bool, rare_match: bool, coverage: float, score: float, matched: int) -> bool:
    """Один редкий термин только уточняет найденный признак; новый требует двух опор."""
    return (known and rare_match and coverage >= 0.6 and score >= 1.2) or (
        not known and matched >= 2 and coverage >= 0.6 and score >= 1.6
    )


def consume_semantic_context(tokens: list[Token], hits: list[Hit], consumed: set[int]) -> None:
    """Убирает слова контекста, подтверждённые документом уже найденного признака."""
    clause_ids = _clause_ids(tokens)
    entries: dict[int, list[CatalogEntry]] = {}
    for hit in hits:
        if isinstance(hit.target, CatalogEntry):
            entries.setdefault(clause_ids[hit.positions[0]], []).append(hit.target)
    for clause_id, docs in entries.items():
        for fragment in _unconsumed_fragments(tokens, consumed, clause_ids, clause_id):
            vectors = [_vector(_document(entry)) for entry in docs]
            terms = [tokens[i].stem for i in fragment]
            context_match = any(all(term in vector for term in terms) for vector in vectors)
            adverb = (
                len(fragment) == 1 and tokens[fragment[0]].text.endswith("но") and len(tokens[fragment[0]].text) >= 5
            )
            if context_match or adverb:
                consumed.update(fragment)
    _consume_bridges(tokens, hits, consumed, clause_ids)


def _document(entry: CatalogEntry) -> str:
    return " ".join((entry.title, *entry.synonyms, entry.description))


def _vector(words: str | Iterable[str]) -> Counter[str]:
    text = words if isinstance(words, str) else " ".join(words)
    return Counter(token.stem for token in tokenize(text) if token.kind == "word" and token.text not in _BOILER)


def _bm25(query: Counter[str], docs: dict[str, Counter[str]]) -> dict[str, float]:
    """BM25 над sparse-векторами каталога; корпус мал, поэтому индекс не нужен."""
    total = len(docs)
    lengths = {code: sum(vector.values()) for code, vector in docs.items()}
    average = sum(lengths.values()) / total if total else 1.0
    result = {code: 0.0 for code in docs}
    for term in query:
        frequency = sum(term in vector for vector in docs.values())
        if not frequency:
            continue
        idf = log((total - frequency + 0.5) / (frequency + 0.5) + 1)
        for code, vector in docs.items():
            tf = vector[term]
            if tf:
                result[code] += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * lengths[code] / average))
    return result


def _clause_ids(tokens: list[Token]) -> list[int]:
    clause, ids = 0, []
    for token in tokens:
        ids.append(clause)
        if token.kind == "sep" or token.text in _BREAK:
            clause += 1
    return ids


def _unconsumed_fragments(
    tokens: list[Token], consumed: set[int], clause_ids: list[int], clause_id: int
) -> list[list[int]]:
    out: list[list[int]] = [[]]
    for i, token in enumerate(tokens):
        if clause_ids[i] != clause_id or i in consumed or token.kind != "word" or token.text in _BOILER:
            if out[-1]:
                out.append([])
            continue
        out[-1].append(i)
    return [fragment for fragment in out if fragment]


def _consume_bridges(tokens: list[Token], hits: list[Hit], consumed: set[int], clause_ids: list[int]) -> None:
    for left in hits:
        if not isinstance(left.target, CatalogEntry):
            continue
        for right in hits:
            same_clause = clause_ids[left.positions[0]] == clause_ids[right.positions[0]]
            if right is left or right.target != left.target or not same_clause:
                continue
            start, end = max(left.positions) + 1, min(right.positions) - 1
            gap = [
                i
                for i in range(start, end + 1)
                if i not in consumed and tokens[i].kind == "word" and tokens[i].text not in _BOILER
            ]
            if len(gap) == 1 and end >= start:
                consumed.update(gap)
