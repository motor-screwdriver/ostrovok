"""Детерминированный фолбэк text.extract без LLM: ключевые слова es/ca/en/ru (+fr/de) с отрицаниями.

Только признаки, где формулировки на сайтах отелей стандартны. Каждое извлечение несёт дословную цитату — предложение
из текста (до 200 знаков), так что общий валидатор цитат её пропускает. Нет совпадений — признака в ответе нет (null).
Точность ниже LLM: фраза «у нас нет бассейна, но рядом есть пляж» разбирается, а ирония и вопросы — нет.
"""

import re
from dataclasses import dataclass
from typing import Any

QUOTE_MAX = 200
_SPLIT = re.compile(r"(?<=[.!?;])\s+|\n+")
# отрицание не дальше 3 слов без знаков препинания перед ключевым словом («no pets», «sin piscina», «без завтрака»)
_NEG_BEFORE = re.compile(
    r"(?:\bno\b|\bnot\b|\bwithout\b|\bsin\b|\bsense\b|\bnon\b|\bnever\b|\bнет\b|\bбез\b|\bне\b|\bkein\w*|\bpas de\b)"
    r"\s+(?:[\w'’-]+\s+){0,3}$",
    re.IGNORECASE,
)
# «pets are not allowed», «питомцы не разрешены»: отрицание в 2 словах после ключевого слова
_NEG_AFTER = re.compile(r"^\s+(?:[\w'’-]+\s+){0,2}(?:not|no|non|не|nicht|pas|нельзя)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Rule:
    keyword: re.Pattern[str]
    # дополнительный сигнал «отель это предлагает»: без него ключевое слово — просто упоминание (завтрак «рядом»)
    offer: re.Pattern[str] | None = None
    # признак строкового типа: значение = цитата, отрицаний нет
    text_value: bool = False
    # отрицание сразу после слова («pets are not allowed»); для остальных опасно: «piscina exterior no climatizada»
    neg_after: bool = False


def _rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


RULES: dict[str, Rule] = {
    "breakfast": Rule(
        _rx(r"breakfast|desayuno|esmorzar|завтрак\w*|petit[- ]d[ée]jeuner|fr[üu]hst[üu]ck"),
        _rx(
            "serv|offer|includ|availab|provid|buffet|enjoy|daily|ofrec|incluid|dispon|sirv|inclòs|servim|ежедневно"
            "|включ|подаётся|подается|подаем|подаём|шведск|предлага|inklusive"
        ),
    ),
    "pool": Rule(
        _rx(
            r"swimming[- ]pool|\bpool\b(?!\s*(?:table|bar\b))|piscina(?!\s+(?:municipal|p[úu]blic))|бассейн\w*"
            r"|piscine|schwimmbad"
        ),
        _rx(
            "outdoor|indoor|rooftop|heated|our|hotel|guest|access|enjoy|dispon|nuestra|nostra|tenim|tenemos"
            "|есть|отел|гост|наш|открыт|крыш"
        ),
    ),
    "rooftop": Rule(
        _rx(
            r"roof[- ]?top|roof terrace|roof garden|sky ?bar|azotea|terrassa (?:a la )?coberta|a la coberta"
            r"|на крыше|на кровле|крыш\w+ террас\w+"
        ),
        _rx(
            "our|hotel|guest|enjoy|offer|has|with|access|bar|pool|view|nuestra|vistas|tenim|tenemos"
            "|есть|гост|доступн|наш|вид|бар"
        ),
    ),
    "pets_allowed": Rule(
        _rx(r"\bpets?\b|\bdogs?\b|mascotas?|mascotes|animales|animals|животн\w+|питомц\w+|haustier"),
        _rx(
            "welcome|allow|accept|friendly|admit|bienvenid|permit|acceptem|admeten|bevinguts"
            "|принима|разреш|можно|допуск|gestattet"
        ),
        neg_after=True,
    ),
    "building_history": Rule(
        _rx(
            r"moderni(?:sme|smo|st[ae]|sta)|art nouveau|art d[ée]co|gaud[ií]|dom[èe]nech|puig i cadafalch"
            r"|edific(?:io|i)\s+(?:hist[oòó]ric\w*|catalogad\w*)|hist[oó]ric building|listed building"
            r"|(?:antigua|antiga)\s+f[aá]brica|former\s+factory|(?:18|19)th[- ]century|siglo\s+(?:xviii|xix|xx)\b"
            r"|segle\s+(?:xviii|xix|xx)\b|памятник\w* архитектур\w*|модерн\b|бывш\w+ фабрик\w+"
        ),
        text_value=True,
    ),
}


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in _SPLIT.split(text) if s.strip()]


def _clip(sentence: str) -> str:
    return sentence if len(sentence) <= QUOTE_MAX else sentence[:QUOTE_MAX].rsplit(" ", 1)[0]


def _polarity(rule: Rule, sentence: str) -> bool | None:
    """True/False — предложение утверждает/отрицает признак; None — упоминание без утверждения."""
    matches = list(rule.keyword.finditer(sentence))
    if not matches:
        return None
    for m in matches:
        if _NEG_BEFORE.search(sentence[: m.start()][-40:]):
            return False
        if rule.neg_after and _NEG_AFTER.search(sentence[m.end() : m.end() + 40]):
            return False
    return True if rule.offer is None or rule.offer.search(sentence) else None


def _decide(rule: Rule, sentences: list[str]) -> tuple[bool | str, str] | None:
    found = [(p, _clip(s)) for s in sentences if (p := _polarity(rule, s)) is not None]
    if not found:
        return None
    if rule.text_value:
        return found[0][1], found[0][1]
    if len({p for p, _ in found}) > 1:  # сайт и утверждает, и отрицает — не угадываем
        return None
    return found[0]


def extract_keywords(text: str, codes: list[str]) -> list[dict[str, Any]]:
    """[{feature_code, value, quote}] для кодов с правилами; нет совпадений или противоречие — кода в ответе нет."""
    items: list[dict[str, Any]] = []
    sentences = _sentences(text)
    for code in codes:
        hit = _decide(RULES[code], sentences) if code in RULES else None
        if hit is not None:
            items.append({"feature_code": code, "value": hit[0], "quote": hit[1]})
    return items
