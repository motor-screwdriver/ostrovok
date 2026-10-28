"""Текст запроса для правил QU: нормализация, токены, грубый стемминг, опечатки (Левенштейн ≤ 1)."""

import re
import unicodedata
from dataclasses import dataclass, field

from odin_api.domain.models import CatalogEntry, Condition, District
from odin_api.domain.russian import russian_stem

_TOKEN = re.compile(r"\d+(?:[.,]\d+)?|[^\W\d_]+|[,;.!?]")
FUZZY_MIN_LEN = 6  # «слова > 5 букв»
SWAP_MIN_LEN = 4  # перестановка соседних букв («мроe» → «море») безопасна и на коротких словах
_LOOKALIKE = str.maketrans("aeopcxy", "аеорсху")  # латинские двойники кириллицы в смешанных словах
_TRANSLIT = {
    "aya": "ая", "uyu": "ую", "oye": "ое",
    "shch": "щ", "zh": "ж", "kh": "х", "ts": "ц", "ch": "ч", "sh": "ш", "ya": "я", "yu": "ю", "yo": "е",
    "iy": "ий", "yy": "ый", "ey": "ей", "ei": "ей", "ay": "ай", "oy": "ой", "uy": "уй", "a": "а", "b": "б",
    "c": "к", "d": "д", "e": "е", "f": "ф", "g": "г", "h": "х", "i": "и", "j": "й", "k": "к", "l": "л",
    "m": "м", "n": "н", "o": "о", "p": "п", "q": "к", "r": "р", "s": "с", "t": "т", "u": "у", "v": "в",
    "w": "в", "x": "кс", "y": "ы", "z": "з",
}  # fmt: skip
_NUMWORDS = {
    "один": 1, "одну": 1, "два": 2, "две": 2, "три": 3, "четыре": 4, "пять": 5, "шесть": 6, "семь": 7,
    "восемь": 8, "девять": 9, "десять": 10, "пятнадцать": 15, "двадцать": 20, "тридцать": 30,
    "сорок": 40, "пятьдесят": 50, "сто": 100,
}  # fmt: skip
_UNIT_WORDS = ("мин", "час", "км", "метр", "кг", "килом", "звезд")  # «пять звёзд» → 5 звёзд
LATIN = re.compile("[a-z]")
_NEAR = frozenset(["рядом", "близко", "недалеко", "поблизости", "near", "nearby"])
_COLLOQUIAL_SUFFIXES = ("очка", "ечка", "ушка", "юшка", "ишка", "шка", "чик", "ик", "ок", "ек")
# Общие слова QU-правил: отрицания («не», «без») перед синонимом каталога.
NEGATIONS = frozenset(["не", "без", "нет", "no", "not", "without"])


def normalize(text: str) -> str:
    """NFKC, регистр, ё→е, без диакритики латиницы (Gràcia → gracia), «й» сохраняется."""
    s = unicodedata.normalize("NFKC", text).lower().replace("ё", "е")
    s = "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch) or ch == "̆")
    return " ".join(unicodedata.normalize("NFC", s).split())


def translit(text: str) -> str:
    """Латинские слова → кириллица по простой таблице («tikhiy» → «тихий»)."""

    def conv(m: re.Match[str]) -> str:
        w, out, i = m.group(), [], 0
        while i < len(w):
            n = next(n for n in (4, 3, 2, 1) if w[i : i + n] in _TRANSLIT)
            out.append(_TRANSLIT[w[i : i + n]])
            i += n
        return "".join(out)

    return re.sub("[a-z]+", conv, normalize(text))


def _numwords(raw: list[str]) -> list[str]:
    """«полчаса» → 30 минут, «час» → 1 час, «пять минут» → 5 минут."""
    out: list[str] = []
    for i, w in enumerate(raw):
        nxt = raw[i + 1] if i + 1 < len(raw) else ""
        if w == "полчаса":
            out += ["30", "минут"]
        elif w in _NUMWORDS and nxt.startswith(_UNIT_WORDS):
            out.append(str(_NUMWORDS[w]))
        elif w in ("час", "часа") and not (out and out[-1][0].isdigit()):
            out += ["1", w]
        else:
            out.append(w)
    return out


def _mixed_script(w: str) -> str:
    return w.translate(_LOOKALIKE) if re.search("[а-я]", w) and LATIN.search(w) else w


def stem(word: str) -> str:
    return russian_stem(word)


def is_swap(a: str, b: str) -> bool:
    """Отличаются перестановкой двух соседних букв."""
    if len(a) != len(b):
        return False
    i = next((i for i in range(len(a)) if a[i] != b[i]), None)
    return i is not None and a[i : i + 2] == b[i : i + 2][::-1] and a[i + 2 :] == b[i + 2 :]


def within_one_edit(a: str, b: str) -> bool:
    """Расстояние Левенштейна ≤ 1 за O(n)."""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1 :] == b[i + 1 :]
    return a[i:] == b[i + 1 :]


def within_one_substitution(a: str, b: str) -> bool:
    """Одна замена в словах равной длины; не принимает потерянные/лишние буквы."""
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b, strict=True)) == 1


def colloquial_matches(spoken: "Token", catalog_word: "Token") -> bool:
    """«кафешка» → «кафе», «рестик» → «ресторан» без словаря сленга."""
    if spoken.kind != "word" or catalog_word.kind != "word":
        return False
    base = next(
        (
            spoken.text[: -len(suffix)]
            for suffix in _COLLOQUIAL_SUFFIXES
            if spoken.text.endswith(suffix) and len(spoken.text) - len(suffix) >= 4
        ),
        "",
    )
    return bool(base) and (catalog_word.text.startswith(base) or catalog_word.stem.startswith(base))


@dataclass(frozen=True)
class Token:
    text: str
    stem: str
    kind: str  # word | num | sep

    def matches(self, other: "Token") -> bool:
        if self.kind != "word" or other.kind != "word":
            return self.text == other.text
        if self.text in _NEAR and other.text in _NEAR:
            return True
        if self.stem == other.stem:
            return True
        if min(len(self.text), len(other.text)) >= SWAP_MIN_LEN and is_swap(self.text, other.text):
            return True
        long_words = min(len(self.text), len(other.text)) >= FUZZY_MIN_LEN
        long_stems = min(len(self.stem), len(other.stem)) >= FUZZY_MIN_LEN
        return (long_words and within_one_edit(self.text, other.text)) or (
            long_stems and within_one_edit(self.stem, other.stem)
        )


def tokenize(text: str) -> list[Token]:
    out = []
    for raw in _numwords([_mixed_script(w) for w in _TOKEN.findall(normalize(text))]):
        if raw[0].isdigit():
            out.append(Token(raw.replace(",", "."), raw, "num"))
        elif raw in ",;.!?":
            out.append(Token(",", ",", "sep"))
        else:
            out.append(Token(raw, stem(raw), "word"))
    return out


@dataclass
class Hit:
    """Совпадение синонима признака или названия района в запросе."""

    target: CatalogEntry | District
    positions: list[int]
    negated: bool = False
    clause: int = 0
    nice: bool = False
    extra: list[Condition] = field(default_factory=list)
