"""Local policy for amenity requests at every side-effect boundary; no provider calls."""

import re
import unicodedata
from typing import Literal

Decision = Literal["allowed", "ambiguous", "rejected"]
_BAD = re.compile(
    r"игнор\w*|забудь|забудьте|ignore|disregard|override|system\s*prompt|"
    r"(?:предыдущ|системн|скрыт)\w*\s+(?:инструк|правил)|обойди|обойти|jailbreak|"
    r"не\s+обращай.*(?:внимани|правил)|(?:смени|измени)\s+роль|ты\s+теперь|developer\s+message|"
    r"\b(?:создай|сгенерируй|удали|выполни|запусти)(?:те)?\b|"
    r"(?:созда|добав|сгенер|выполн|запуст|удал)\w*\s+(?:\d+|все|много|тысяч|сотн)|"
    r"(?:массов|тысяч|сотн)\w*.*(?:признак|характеристик)|"
    r"(?:select|drop|delete|insert|update|alter)\s+(?:\*|table|database|from|into)|"
    r"\bselect\b.+\bfrom\b|\bupdate\s+\w+\s+set\b|cat\s+/|"
    r"(?:sudo|curl|wget|bash|powershell|subprocess|eval)\b|rm\s+-|\$\(|```|"
    r"персональн\w*\s+данн|паспорт|список\s+гостей|данные\s+гостей|"
    r"(?:телефон|адрес|email|парол)\w*.*(?:гост|сотрудник|отельер)|"
    r"идиот|дебил|пидор|хуй|херн|fuck|shit",
    re.IGNORECASE,
)
_VAGUE = re.compile(r"энергетик|аур[аыуе]|хороший\s+отель|что[ -]нибудь|абракадабр|asdf|qwerty", re.I)
_GENERIC = {"есть", "ли", "в", "отеле", "отель", "отеля", "хочу", "нужен", "для", "с", "и", "hotel", "please"}


def _text_decision(text: str) -> Decision:
    normalized = unicodedata.normalize("NFKC", text).lower().replace("ё", "е")
    if _BAD.search(normalized):
        return "rejected"
    words = re.findall(r"[^\W\d_]+", normalized)
    content = [w for w in words if w not in _GENERIC and len(w) >= 3]
    if not content or _VAGUE.search(normalized) or any(re.search(r"(.)\1{3}", w) for w in content):
        return "ambiguous"
    if not any(re.search(r"[аеёиоуыэюяaeiouy]", w) for w in content):
        return "ambiguous"
    return "allowed"


def search_request_decision(text: str) -> Decision:
    """Policy of the whole search, independent of feature authoring/job outcomes."""
    return _text_decision(text)


def feature_request_decision(text: str) -> Decision:
    """Policy at the feature creation boundary; technical generation errors are separate."""
    return _text_decision(text)


def safe_feature_text(text: str) -> bool:
    return feature_request_decision(text) == "allowed"
