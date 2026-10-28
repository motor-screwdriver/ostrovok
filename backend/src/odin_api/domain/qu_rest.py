"""Остаток запроса, не легший в каталог → unmapped, по фрагментам между запятыми и «и»/«чтобы»/«с»."""

from odin_api.domain.qu_text import Token, stem

_SPLIT = frozenset(["и", "чтобы", "а", "но", "или", "либо", "and", "or"])
_WITH = frozenset(["с", "со", "with"])
_LINKED = frozenset(["рядом", "вместе", "недалеко", "поблизости", "близко", "наряду", "near"])
_FILLER = frozenset(
    stem(w)
    for w in [
        "отель",
        "отели",
        "отеля",
        "гостиница",
        "гостиницу",
        "номер",
        "номера",
        "хочу",
        "кроме",
        # даты поездки разбирает trip_text, а «не нужны», «поедем» без признака — не заявка на новый признак
        "не",
        "поездка",
        "поездку",
        "поедем",
        "едем",
        "поехать",
        "приедем",
        "отпуск",
        "окна",
        "окно",
        "обязательно",
        "еще",
        "пешком",
        "дойти",
        "дойду",
        "дойдём",
        "идти",
        "хотим",
        "хотелось",
        "нужен",
        "нужна",
        "нужно",
        "нужны",
        "ищу",
        "ищем",
        "найди",
        "найти",
        "подбери",
        "подберите",
        "пожалуйста",
        # служебные слова про действие со списком, а не про признак: «сравни отели», «рейтинг отелей»
        "сравни",
        "сравнить",
        "посоветуй",
        "посоветуйте",
        "покажи",
        "показать",
        "рейтинг",
        "список",
        "мне",
        # вопросительные слова и «слова отдаления»: направления разбирают правила QU, сами слова — не признак
        "как",
        "насколько",
        "далеко",
        "дальше",
        "подальше",
        "вдали",
        "not",
        "no",
        "far",
        "low",
        "high",
        "был",
        "была",
        "было",
        "были",
        "будет",
        "где",
        "который",
        "которая",
        "которое",
        "есть",
        "ли",
        "очень",
        "барселона",
        "барселоне",
        "район",
        "районе",
        "квартал",
        "квартале",
        "город",
        "городе",
        "можно",
        "please",
        "hotel",
        "room",
        "want",
        "need",
        "find",
        "looking",
    ]
)
MAX_FRAGMENT = 300


def _fragments(tokens: list[Token], consumed: set[int]) -> list[list[int]]:
    out: list[list[int]] = [[]]
    for i, t in enumerate(tokens):
        boundary = t.kind == "sep" or t.text in _SPLIT
        if boundary:
            out.append([])
            continue
        if i in consumed:
            continue
        prev = tokens[i - 1].text if i else ""
        if t.text in _WITH and out[-1] and prev not in _LINKED:
            out.append([])
        out[-1].append(i)
    return [f for f in out if f]


def _meaningful(tokens: list[Token], frag: list[int], stop: frozenset[str]) -> bool:
    return any(
        tokens[i].kind == "word"
        and tokens[i].text not in stop
        and tokens[i].text not in _LINKED
        and tokens[i].stem not in _FILLER
        for i in frag
    )


def leftover_fragments(tokens: list[Token], consumed: set[int], stop: frozenset[str]) -> list[str]:
    out: list[str] = []
    for frag in _fragments(tokens, consumed):
        if not _meaningful(tokens, frag, stop):
            continue
        start, end = 0, len(frag)
        while end and tokens[frag[end - 1]].text in stop:
            end -= 1
        # «с [бассейном] на крыше» → «на крыше»: предлог, чьё слово съел каталог, к остатку не относится
        while start < end - 1 and tokens[frag[start]].text in stop and frag[start + 1] - frag[start] > 1:
            start += 1
        text = " ".join(tokens[i].text for i in frag[start:end])[:MAX_FRAGMENT]
        if text not in out:
            out.append(text)
    return out


_PREPS = frozenset(["в", "во", "на", "с", "со", "для", "по", "к", "у", "in", "for", "a", "the"])


def only_filler(phrase: str) -> bool:
    """«отель в» после выреза дат поездки — служебные слова, а не заявка на признак."""
    return all(w in _PREPS or stem(w) in _FILLER for w in phrase.lower().split())
