"""Остаток латинского запроса после разбора транслитом: обратно в латиницу, без служебных английских слов."""

import re

from odin_api.domain.models import ParsedQuery
from odin_api.domain.qu_text import normalize, translit

EN_FILLER = frozenset(
    [
        "hotel",
        "hotels",
        "room",
        "rooms",
        "with",
        "of",
        "near",
        "the",
        "a",
        "an",
        "in",
        "and",
        "for",
        "to",
        "view",
        "from",
        "please",
        "want",
        "need",
    ]
)


def latin_unmapped(parsed: ParsedQuery, text: str) -> ParsedQuery:
    """«хотел витх руфтоп» → «rooftop»: остаток идёт в заявку на новый признак и в объяснение,
    кириллица из английского и служебные слова там непонятны."""
    back = {translit(w): w for w in re.findall("[a-z]+", normalize(text))}
    unmapped = []
    for phrase in parsed.unmapped:
        kept = [w for w in (back.get(x, x) for x in phrase.split()) if w not in EN_FILLER]
        if kept:
            unmapped.append(" ".join(kept))
    return parsed.model_copy(update={"unmapped": unmapped})
