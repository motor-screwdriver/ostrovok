"""Консервативная проверка наличия услуги завтрака по контексту, без LLM."""

import re
import unicodedata

TOPIC = re.compile(r"breakfast|desayuno|esmorzar|завтрак|petit[- ]d[ée]jeuner|fr[üu]hst[üu]ck", re.I)
SPLIT = re.compile(r"(?<=[.!?;])\s+|\n+")
QUALIFIED = re.compile(
    r"\?|\b(?:if|might|may|could|only|upon request|on request|subject to|selected|package|booking|reservation|"
    r"weekends?|weekdays?|nearby|next door|across the street|not included|no incluido|no incl[oò]s)\b|"
    r"primera noche|al contratar|res[eé]rva|domingos|s[áa]bados|de lunes a viernes|solo |s[oó]lo |"
    r"bajo petici[oó]n|рядом|поблизости|"
    r"по запросу|только|при бронировании|не включ|первую ночь|планиру|возможно|выходным|будням|"
    r"sur demande|non inclus|auf anfrage|nicht inbegriffen|"
    r"\b(?:other hotels?|partner|off-site|neighbouring|neighboring|competitor|elsewhere|seasonal|seasonally|"
    r"during|before|after|holidays?|conditions apply|terms apply|nur)\b|"
    r"in (?:the|your|our) rooms?|room service|в номер|en la habitaci[oó]n|im zimmer|en chambre|"
    r"for (?:children|adults|suite|non-residents)|para ni[nñ]os|для детей|в другом отеле|en otro hotel|"
    r"temporada|verano|invierno|летом|зимой|в сезон|по предварительн|"
    r"from (?:january|february|march|april|may|june|july|august|september|october|november|december)",
    re.I,
)
NEGATIVE = re.compile(
    r"(?:do not|does not|don't|doesn't|never|no longer|cannot|can't)\s+(?:\w+\s+){0,2}"
    r"(?:serve|offer|provide)\s+(?:\w+\s+){0,3}breakfast|"
    r"breakfast\s+(?:service\s+)?(?:is\s+)?(?:not (?:served|offered|provided|available)|unavailable)|"
    r"no breakfast\s+(?:is\s+)?(?:served|offered|available)|we have no breakfast|"
    r"no\s+(?:servimos|ofrecemos|se sirve|hay)\s+(?:\w+\s+){0,2}desayuno|"
    r"desayuno\s+no\s+(?:se sirve|est[aá] disponible)|no\s+(?:servim|oferim)\s+esmorzar|"
    r"завтрак\w*\s+(?:не\s+(?:пода[её]тся|предлагается|доступен)|нет)|"
    r"не\s+(?:пода[её]м|предлагаем|предоставляем)\s+завтрак|"
    r"ne servons pas de petit[- ]d[ée]jeuner|kein fr[üu]hst[üu]ck",
    re.I,
)
POSITIVE = re.compile(
    r"(?:we|our hotel|our restaurant)\s+(?:serve|offer|provide)\s+(?:\w+\s+){0,3}breakfast|"
    r"our guests can enjoy\s+(?:\w+\s+){0,3}breakfast|"
    r"breakfast\s+(?:buffet\s+)?(?:is\s+)?(?:served|offered|provided|available)|"
    r"(?:servimos|ofrecemos|disponemos de|incluimos)\s+(?:\w+\s+){0,3}desayuno|"
    r"(?:nuestro|nostre) hotel.{0,80}(?:desayuno|esmorzar) buffet|"
    r"(?:desayuno|esmorzar)\s+(?:est[aá]\s+)?(?:disponible|incluido|incl[oò]s)|"
    r"(?:servim|oferim)\s+(?:\w+\s+){0,2}esmorzar|"
    r"завтрак\w*\s+(?:пода[её]тся|предлагается|доступен)|"
    r"(?:пода[её]м|предлагаем|предоставляем)\s+(?:\w+\s+){0,2}завтрак|"
    r"servons.{0,30}petit[- ]d[ée]jeuner|fr[üu]hst[üu]ck.{0,20}serviert",
    re.I,
)


NEGATION = re.compile(r"\b(?:not|never|no|without|cannot|can't|sin|sense|kein\w*|nicht|pas|не|нет|без)\b", re.I)


def verdict(context: str) -> bool | None:
    text = unicodedata.normalize("NFKC", context)
    if not TOPIC.search(text) or QUALIFIED.search(text):
        return None
    if NEGATIVE.search(text):
        return False
    return True if POSITIVE.search(text) and not NEGATION.search(text) else None


def quote_context(text: str, quote: str) -> str | None:
    start = text.find(quote) if quote else -1
    if start < 0:
        return None
    # Весь абзац вокруг утверждения сохраняет соседние ограничения, в том числе после короткой цитаты.
    left = text.rfind("\n", 0, start) + 1
    right = text.find("\n", start + len(quote))
    end = right if right >= 0 else len(text)
    following = text[end + 1 :].split("\n", 1)[0]
    if QUALIFIED.search(following):
        end += 1 + len(following)
    return text[left:end].strip()


def claim_check(text: str, quote: str, value: bool) -> tuple[str, str]:
    context = quote_context(text, quote)
    if context is None:
        return "unverified", ""
    # ponytail: строгая семантическая проверка пока только breakfast; прочие признаки не повышают доверие.
    statements = [p for p in SPLIT.split(text) if TOPIC.search(p)]
    polarities = {v for p in statements if (v := verdict(p)) is not None}
    if len(polarities) > 1:
        return "contradiction", context
    actual = verdict(context)
    if actual is None:
        return "unverified", context
    if actual is not value:
        return "wrong_value", context
    # Оговорка в другом абзаце не должна исчезать при выборе удобной цитаты.
    if verdict(quote) is not value or any(QUALIFIED.search(p) for p in statements):
        return "unverified", context
    return "confirmed", context
