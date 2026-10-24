"""Честный фолбэк без LLM: фразу, которой нет в лексиконе, оформляем как признак, который знает только отельер.

boolean, уровень hotel, без tool_hints, вопрос «Есть ли в отеле: …?». Источника данных у такого признака нет —
значения придут из ответов отельеров, и в ответе задачи это сказано прямо.
"""

import hashlib
import re

from odin_common.catalog import FeatureSpec
from odin_common.llm import normalize_text

from odin_agents.application.lexicon import WORD

# ведущие служебные слова, которые не нужны в названии: «с джакузи» → «Джакузи»
_LEAD = {
    "с",
    "со",
    "в",
    "во",
    "на",
    "и",
    "есть",
    "хочу",
    "хотим",
    "нужен",
    "нужна",
    "нужно",
    "нужны",
    "чтобы",
    "был",
    "была",
    "было",
}
# слова без собственного смысла: фраза только из них — не признак («отель недалеко»)
_GENERIC = _LEAD | {
    "отель", "отеля", "отеле", "отели", "гостиница", "номер", "номера", "рядом", "недалеко", "поблизости", "близко",
    "хороший", "хорошо", "хорошая", "хорошее", "красивый", "красиво", "удобный", "удобно", "приятный", "нормальный",
    "очень", "что", "это", "для", "из", "по", "от", "до", "за", "под", "над", "при", "или", "the", "a", "with", "hotel",
}  # fmt: skip
MAX_PHRASE = 120
_TR = dict(zip("абвгдезийклмнопрстуфыэ", "abvgdezijklmnoprstufye", strict=True))
_TR |= {
    "ж": "zh",
    "х": "kh",
    "ц": "ts",
    "ч": "ch",
    "ш": "sh",
    "щ": "sch",
    "ъ": "",
    "ь": "",
    "ю": "yu",
    "я": "ya",
    "ё": "e",
}


def clean_phrase(text: str) -> str:
    """Фраза без ведущих «с/в/есть/хочу…», в нижнем регистре, пробелы схлопнуты."""
    words = normalize_text(text).split()
    while words and words[0] in _LEAD:
        words.pop(0)
    return " ".join(words)


def has_substance(phrase: str) -> bool:
    content = [w for w in WORD.findall(phrase) if w not in _GENERIC and len(w) >= 3]
    return bool(content) and len(phrase) <= MAX_PHRASE


def _slug(phrase: str) -> str:
    words = [w for w in WORD.findall(phrase) if w not in _GENERIC]
    latin = "".join(_TR.get(ch, ch) for w in words for ch in w + " ")
    return re.sub(r"[^a-z0-9]+", "_", latin).strip("_")[:28].strip("_") or "x"


def spec_from_phrase(text: str) -> FeatureSpec | None:
    """None — фраза слишком общая, чтобы быть признаком."""
    phrase = clean_phrase(text)
    if not has_substance(phrase):
        return None
    digest = hashlib.sha1(phrase.encode()).hexdigest()[:6]
    title = phrase[0].upper() + phrase[1:]
    return FeatureSpec.model_validate(
        {
            "code": f"hq_{_slug(phrase)}_{digest}",
            "title_ru": title,
            "description_ru": f"{title}: есть ли это в отеле. Автоматического источника данных нет — значение "
            "приходит только из ответов отельеров, ничего не угадывается.",
            "group": "hotelier",
            "level": "hotel",
            "ttl_days": 180,
            "value_schema": {"type": "boolean"},
            "tool_hints": [],
            "ask_hotelier": {
                "template_ru": f"Есть ли в отеле: {phrase}?",
                "fields": {"available": "boolean", "note": "string"},
                "value_field": "available",
            },
            "query": {
                "synonyms_ru": list(dict.fromkeys([phrase, normalize_text(text)])),
                "default_op": "eq",
                "default_value": True,
            },
            "status": "experimental",
            "created_by": "agent",
        }
    )
