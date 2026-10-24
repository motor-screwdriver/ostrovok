"""Валидатор цитат text.extract: цитата обязана дословно входить в исходный текст после нормализации."""

import unicodedata
from typing import Any

_QUOTES = str.maketrans({c: '"' for c in "«»“”„‟\"'‘’‚‛‹›"})


def normalize(text: str) -> str:
    """NFKC (в т.ч. неразрывный пробел → пробел), единый тип кавычек, нижний регистр, схлопнутые пробелы."""
    return " ".join(unicodedata.normalize("NFKC", text).translate(_QUOTES).lower().split())


def quote_in_text(quote: str, text: str) -> bool:
    q, t = normalize(quote), normalize(text)
    return bool(q) and len(q) <= len(t) and q in t


def keep_verified(items: list[dict[str, Any]], text: str) -> tuple[list[dict[str, Any]], int]:
    """Оставляет извлечения с проверенной цитатой; возвращает (оставленные, число отброшенных)."""
    kept = [it for it in items if isinstance(it.get("quote"), str) and quote_in_text(it["quote"], text)]
    return kept, len(items) - len(kept)
