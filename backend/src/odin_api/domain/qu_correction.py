"""Консервативная коррекция опечаток по словам, уже известным каталогу."""

import re

from odin_api.domain.models import CatalogEntry, District
from odin_api.domain.qu_text import normalize, stem, tokenize

_WORD = re.compile(r"[^\W\d_]+")
_FEMININE_ENDINGS = frozenset(["а", "я"])
_FEMININE_FORMS = frozenset(["ой", "ою", "у", "е", "ы", "и", "ам", "ами", "ах"])
#: Длина слова → сколько правок допустимо внутри фразы. Короткие слова («кг», «до», «у») не исправляются:
#: две правки превращали «10 кг, рядом» в «10 кафе рядом», и вес собаки становился расстоянием до парка.
_SHORT_WORD = 3


def _max_edits(word: str) -> int:
    if len(word) <= _SHORT_WORD:
        return 0
    return 1 if len(word) <= 5 else 2


def _known_words(catalog: list[CatalogEntry], districts: list[District]) -> frozenset[str]:
    """Слова и основы каталога (титулы, синонимы, описания, районы): такое слово — не опечатка.

    «Рядом с портом» не превращается в «рядом с парком»: порт — осмысленное слово каталога
    (описание круизных толп), хотя и лежит в двух правках от «парка»."""
    texts = [f"{e.title} {' '.join(e.synonyms)} {e.description}" for e in catalog]
    texts += [f"{d.name} {' '.join(d.aliases)}" for d in districts]
    words = [t.text for text in texts for t in tokenize(text) if t.kind == "word"]
    return frozenset(w for w in words if len(w) >= 4) | frozenset(stem(w) for w in words if len(w) >= 5)


def correct_catalog_typos(text: str, catalog: list[CatalogEntry], districts: list[District]) -> str:
    """Исправляет лишь единственный однозначный близкий термин из каталога.

    ponytail: каталог мал, поэтому сравнение каждого слова с его лексиконом не требует индекса.
    При росте свыше 5000 терминов заменить на BK-tree, сохранив правило однозначности.
    """
    phrases = _phrases(catalog, districts)
    terms = {term for phrase in phrases for term in phrase if len(term) >= 5}
    known = _known_words(catalog, districts)
    words = list(_WORD.finditer(text))
    replacements = _phrase_replacements(words, phrases, known)
    index = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal index
        replacement = replacements.get(index) or _correct_word(match.group(), terms, known)
        index += 1
        if replacement == match.group():
            return replacement
        return _case_like(match.group(), _preserve_ending(match.group(), replacement))

    return _WORD.sub(replace, text)


def _phrases(catalog: list[CatalogEntry], districts: list[District]) -> list[tuple[str, ...]]:
    phrases = [phrase for entry in catalog for phrase in (entry.title, *entry.synonyms)]
    phrases.extend(name for district in districts for name in (district.name, *district.aliases))
    return [
        tuple(token.text for token in tokenize(phrase) if token.kind == "word")
        for phrase in phrases
        if len(tokenize(phrase)) >= 2
    ]


def _phrase_replacements(
    words: list[re.Match[str]], phrases: list[tuple[str, ...]], known: frozenset[str]
) -> dict[int, str]:
    best: dict[int, tuple[int, str]] = {}
    normalized = [normalize(match.group()) for match in words]
    for phrase in phrases:
        if len(phrase) < 2:
            continue
        for start in range(len(words) - len(phrase) + 1):
            window = normalized[start : start + len(phrase)]
            if any(_is_known(word, known) for word in window):
                continue  # слово из словаря каталога — не опечатка: «рядом с портом» не «рядом с парком»
            distances = [_term_distance(word, term) for word, term in zip(window, phrase, strict=True)]
            too_far = any(d > _max_edits(word) for d, word in zip(distances, window, strict=True))
            if too_far or sum(distances) > len(phrase):
                continue
            if not any(distance == 0 for distance in distances):
                continue
            for offset, (distance, term) in enumerate(zip(distances, phrase, strict=True)):
                if not distance:
                    continue
                found = best.get(start + offset)
                if found is None or distance < found[0]:
                    best[start + offset] = distance, term
    return {index: term for index, (_, term) in best.items()}


def _is_known(word: str, known: frozenset[str]) -> bool:
    return word in known or (len(word) >= 5 and stem(word) in known)


def _correct_word(word: str, terms: set[str], known: frozenset[str]) -> str:
    normalized = normalize(word)
    if len(normalized) < 5 or normalized in terms or _is_known(normalized, known):
        return word
    ranked = sorted((_distance(normalized, term, 1), term) for term in terms)
    if not ranked:
        return word
    spelling, replacement = ranked[0]
    tied = len(ranked) > 1 and ranked[1][0] == spelling
    if tied or spelling > 1:
        return word
    return replacement


def _term_distance(word: str, term: str) -> int:
    return min(_distance(word, term, 2), _distance(stem(word), stem(term), 2))


def _distance(left: str, right: str, limit: int) -> int:
    if abs(len(left) - len(right)) > limit:
        return limit + 1
    prev_prev: list[int] | None = None
    prev = list(range(len(right) + 1))
    for i, char in enumerate(left, start=1):
        current = [i]
        for j, other in enumerate(right, start=1):
            cost = int(char != other)
            value = min(prev[j] + 1, current[j - 1] + 1, prev[j - 1] + cost)
            if prev_prev is not None and i > 1 and j > 1 and char == right[j - 2] and left[i - 2] == other:
                value = min(value, prev_prev[j - 2] + 1)
            current.append(value)
        prev_prev, prev = prev, current
    return prev[-1]


def _case_like(source: str, replacement: str) -> str:
    if source.isupper():
        return replacement.upper()
    return replacement.capitalize() if source.istitle() else replacement


def _preserve_ending(source: str, replacement: str) -> str:
    """Сохраняет падеж после исправления основы: «терассой» → «террасой»."""
    normalized = normalize(source)
    source_stem = stem(normalized)
    suffix = normalized.removeprefix(source_stem)
    if not replacement.endswith(tuple(_FEMININE_ENDINGS)) or suffix not in _FEMININE_FORMS:
        return replacement
    return stem(replacement) + suffix
