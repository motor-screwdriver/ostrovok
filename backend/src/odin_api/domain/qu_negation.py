"""Отрицание и слова отдаления перед синонимом каталога.

«не тусовки» — отрицание перед синонимом; «не хочу тусовки» — то же через слово желания;
«подальше от метро» — переворот направления у признаков-расстояний. «Не далеко» — близко,
а «как далеко» — вопрос о расстоянии: переворота нет.
"""

from odin_api.domain.models import CatalogEntry, District
from odin_api.domain.qu_text import NEGATIONS, Token, tokenize

WISH_WORDS = frozenset(
    [
        "хочу",
        "хотим",
        "хотела",
        "хотелось",
        "хочется",
        "нужен",
        "нужна",
        "нужно",
        "нужны",
        "надо",
        "нравится",
        "нравятся",
        "предпочитаю",
        "предпочитаем",
        "ищу",
        "ищем",
    ]
)
AWAY_WORDS = frozenset(["подальше", "далеко", "дальше", "вдали"])
HOW_FAR_WORDS = frozenset(["как", "насколько"])


def away_inversion(target: CatalogEntry | District) -> bool:
    """«Подальше от метро» осмысленно только для признаков-расстояний (числовые lte/gte)."""
    return isinstance(target, CatalogEntry) and target.default_op in ("lte", "gte")


def _back_word(tokens: list[Token], content: list[int], k: int, consumed: set[int]) -> str:
    """Слово на две позиции назад от синонима, если оно свободно и без разделителя («не хочу X»)."""
    if k < 2:
        return ""
    prev2 = content[k - 2]
    if prev2 in consumed or any(tokens[j].kind == "sep" for j in range(prev2, content[k - 1])):
        return ""
    return tokens[prev2].text


def negation_before(
    tokens: list[Token], content: list[int], k: int, consumed: set[int], *, away_ok: bool = False
) -> int | None:
    """Позиция слова-отрицания перед окном синонима (None — отрицания нет)."""
    if k == 0:
        return None
    prev = content[k - 1]
    if prev in consumed or any(tokens[j].kind == "sep" for j in range(prev, content[k])):
        return None
    text, back = tokens[prev].text, _back_word(tokens, content, k, consumed)
    if text in NEGATIONS:
        return prev
    if text in WISH_WORDS and back in NEGATIONS:
        return content[k - 2]
    if text in AWAY_WORDS and away_ok:
        return None if back in NEGATIONS | HOW_FAR_WORDS else prev
    return None


def negation_stems(entry: CatalogEntry) -> frozenset[str]:
    """Основы синонимов-отрицаний («без ночных баров»): признак уже кодирует «нет плохого»,
    и внешнее «не хочу шума от баров» не должно инвертировать его в «шумно»."""
    out: set[str] = set()
    for phrase in entry.synonyms:
        words = [t for t in tokenize(phrase) if t.kind == "word"]
        if words and words[0].text in NEGATIONS:
            out.update(t.stem for t in words[1:])
    return frozenset(out)


def negated_context(tokens: list[Token], first: int) -> bool:
    """«не хочу шумный район»: boiler-слова съели отрицание, а смысл у фразы обратный.

    Назад от первого совпавшего слова: отрицание сразу, через слово желания («не нужны тусовки»)
    или слово отдаления («подальше от клубов»)."""
    i = first - 1
    while i >= 0 and tokens[i].kind == "word":
        text = tokens[i].text
        behind = tokens[i - 1].text if i else ""
        if text in NEGATIONS or (text in AWAY_WORDS and behind not in HOW_FAR_WORDS):
            return True
        if text not in WISH_WORDS:
            break
        i -= 1
    return False
