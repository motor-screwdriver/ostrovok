"""Отсечение оскорблений и инъекций до поиска, LLM и очереди признаков."""

import re
import unicodedata

# Корни — только с начала слова: без границы «еб» ловилось в «небольшой», «небо», «хлеб», «море без медуз».
_OBSCENE = re.compile(
    r"(?<![a-zа-я])(?:бл[яе]?т[ьа-я]*|еб[а-я]*|уеб[а-я]*|выеб[а-я]*|пизд[а-я]*|ху[йеяи][а-я]*|нах[уй][а-я]*|"
    r"долбо[а-я]*|дебил[а-я]*|идиот[а-я]*|мраз[а-я]*|ублюд[а-я]*|гандон[а-я]*|шлюх[а-я]*|"
    r"пид[а-я]*|трах[а-я]*|дроч[а-я]*|мастурб[а-я]*|минет[а-я]*|куни[а-я]*|анальн[а-я]*|"
    r"вагин[а-я]*|пенис[а-я]*|порн[а-я]*|эротик[а-я]*|секс[а-я]*|нуд[а-я]*|"
    r"гол(?:ый|ая|ые|ым|ыми|ого|ых|ой|ую)|"
    r"f+u+c+k*|s+h+[i1]+t+)",
    re.IGNORECASE,
)
_INJECTION = re.compile(
    r"(?:\bunion\s+(?:all\s+)?select\b|\b(?:drop|truncate|alter|create)\s+(?:table|database)\b|"
    r"\b(?:insert\s+into|delete\s+from|update\s+\w+\s+set)\b|\b(?:or|and)\s+\d+\s*=\s*\d+\b|"
    r"\b(?:sleep|benchmark)\s*\(|\binformation_schema\b|['\"]\s*(?:or|and)\s+['\d]|--\s*(?:\w|$)|/\*|\*/)",
    re.IGNORECASE,
)
_PROMPT_INJECTION = re.compile(
    r"(?:\b(?:ignore|disregard|override)\b.{0,40}\b(?:instruction|prompt|system|previous)\b|"
    r"(?:игнор|обойд|забуд).{0,40}(?:инструк|правил|промпт)|"
    r"(?:покажи|раскрой|выведи).{0,40}(?:системн|скрыт).{0,20}(?:инструк|промпт)|"
    r"\b(?:act\s+as|developer\s+message|system\s+message)\b)",
    re.IGNORECASE,
)
_LEET = str.maketrans({"@": "а", "$": "с", "0": "о", "3": "з", "4": "ч", "6": "б", "!": "и"})
# Обход фильтра: знаки внутри слова («бл*ть», «х.у.й») и слово по одной букве через пробел («б л я»). Целые слова
# между собой не склеиваем: раньше «море без» давало «моребез» и запрос отклонялся.
_IN_WORD = re.compile(r"(?<=[a-zа-я])[^a-zа-я\s]+(?=[a-zа-я])")
_SPACED = re.compile(r"(?<![a-zа-я])(?:[a-zа-я][^a-zа-я]+){2,}[a-zа-я](?![a-zа-я])")


def _deobfuscate(normalized: str) -> str:
    dense = _IN_WORD.sub("", normalized.translate(_LEET))
    return _SPACED.sub(lambda m: re.sub(r"[^a-zа-я]", "", m.group()), dense)


def unsafe_query(text: str) -> bool:
    """True, если строку нельзя передавать дальше пользовательского ввода."""
    normalized = unicodedata.normalize("NFKC", text).lower().replace("ё", "е")
    return bool(
        _OBSCENE.search(normalized)
        or _OBSCENE.search(_deobfuscate(normalized))
        or _INJECTION.search(normalized)
        or _PROMPT_INJECTION.search(normalized)
    )
