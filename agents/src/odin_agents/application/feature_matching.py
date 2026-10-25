"""Conservative clause equivalence for the creation boundary, without a backend dependency."""

import re

from odin_common.catalog import FeatureSpec
from odin_common.llm import normalize_text

_BOILER = frozenset(["есть", "ли", "в", "во", "на", "отеле", "отель", "отеля", "для", "с", "наличие"])
_ENDING = re.compile(
    r"(?:ыми|ими|ого|его|ому|ему|ая|яя|ое|ее|ые|ие|ый|ий|ой|ей|ом|ем|ам|ям|ах|ях|ов|ев|ую|юю|ых|их|ью|[аяоеыиуюьй])$"
)


def _words(text: str) -> set[str]:
    words = re.findall(r"[^\W\d_]+", normalize_text(text))
    # ponytail: suffixes cover catalogue inflections; broader paraphrases need approved synonyms.
    return {_ENDING.sub("", w) if len(w) > 5 else w for w in words if w not in _BOILER}


def equivalent_spec(text: str, existing: list[FeatureSpec]) -> FeatureSpec | None:
    if re.search(r"\d|\b(?:не|без|нет|и|или|но)\b", normalize_text(text)):
        return None
    words = _words(text)
    if len(words) < 4:
        return None
    best: tuple[int, FeatureSpec] | None = None
    for spec in existing:
        title = _words(spec.title_ru)
        vocab = _words(" ".join((spec.title_ru, spec.description_ru, *spec.query.synonyms_ru)))
        anchors = len(words & title)
        if (
            spec.value_schema.type == "boolean"
            and words <= vocab
            and anchors >= max(2, len(title) * 0.6)
            and (best is None or anchors > best[0])
        ):
            best = anchors, spec
    return best[1] if best else None


def inflected_phrase(text: str, phrase: str) -> bool:
    def tokens(value: str) -> list[str]:
        return [
            _ENDING.sub("", word) if len(word) > 5 else word for word in re.findall(r"[^\W\d_]+", normalize_text(value))
        ]

    source, wanted = tokens(text), tokens(phrase)
    return bool(wanted) and any(source[i : i + len(wanted)] == wanted for i in range(len(source) - len(wanted) + 1))
