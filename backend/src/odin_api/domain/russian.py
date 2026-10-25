"""Small inflection normalizer shared by catalogue phrases and queries, without an NLP runtime."""

from functools import lru_cache

# ponytail: inflection paradigms, not full lemmatization; conceptual paraphrases stay in FeatureSpec.
# At ambiguous derivation, preserve the clause for schema-validated LLM clarification.
_ENDINGS = tuple(
    sorted(
        {
            "иями",
            "ями",
            "ами",
            "ыми",
            "ими",
            "ого",
            "его",
            "ому",
            "ему",
            "иях",
            "иям",
            "ией",
            "ая",
            "яя",
            "ое",
            "ее",
            "ые",
            "ие",
            "ый",
            "ий",
            "ой",
            "ей",
            "ым",
            "им",
            "ом",
            "ем",
            "ам",
            "ям",
            "ах",
            "ях",
            "ов",
            "ев",
            "ую",
            "юю",
            "ых",
            "их",
            "ью",
            "ия",
            "ии",
            "ию",
            "ены",
            "ено",
            "ена",
            "а",
            "я",
            "о",
            "е",
            "ы",
            "и",
            "у",
            "ю",
            "ь",
            "й",
        },
        key=lambda s: (-len(s), s),
    )
)
_INDECLINABLE = {"метро", "такси", "wifi"}


@lru_cache(maxsize=4096)
def russian_stem(word: str) -> str:
    word = word.lower().replace("ё", "е")
    if word in _INDECLINABLE:
        return word
    return next((word[: -len(end)] for end in _ENDINGS if word.endswith(end) and len(word) - len(end) >= 3), word)
