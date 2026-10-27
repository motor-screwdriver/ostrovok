"""Фолбэк без LLM для «вид на Torre Glòries»: признак видимости ориентира, который view.visibility ищет в Wikidata.

Только для собственных имён (латиница или заглавная буква): «вид на море/закат/город» — это уже признаки каталога или
общие слова, а не ориентир. Не найдётся в Wikidata — инструмент ответит invalid_input, значение останется неизвестным.
"""

import hashlib
import re

from odin_common.catalog import FeatureSpec

VIEW = re.compile(r"(?:\bвид\w*|\bвидн\w*|\bview\w*)\s+(?:на|of|to|on|onto)\s+(?:the\s+)?(?P<name>[^,.;!?]+)", re.I)
GENERIC = re.compile(
    r"^(?:мор|закат|рассвет|город|парк|гор[аыу]|улиц|двор|бассейн|сад|sea|sunset|city|park|pool)", re.I
)
MAX_NAME = 60
VALUE_SCHEMA = {
    "type": "boolean",
    "details_schema": {
        "type": "object",
        "properties": {"share": {"type": "number"}, "from_floor": {"type": "integer"}},
    },
}
TAIL = re.compile(r"\s+(?:из|с|со|от|и|или|чтобы|from|and|with|in)\s.*$", re.I)  # «… из номера», «… и тихо»


def landmark_name(text: str) -> str | None:
    m = VIEW.search(text)
    name = TAIL.sub("", " ".join(m.group("name").split()) + " ").strip() if m else ""
    proper = bool(re.search(r"[A-Za-zÀ-ÿ]", name)) or name[:1].isupper()
    if not name or len(name) > MAX_NAME or GENERIC.match(name) or not proper:
        return None
    return name.title() if name.islower() else name  # поиск нормализует текст: «torre glories» → «Torre Glories»


def spec_from_view(text: str) -> FeatureSpec | None:
    name = landmark_name(text)
    if name is None:
        return None
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")[:24].strip("_") or "x"
    digest = hashlib.sha1(name.lower().encode()).hexdigest()[:6]
    return FeatureSpec.model_validate(
        {
            "code": f"view_{slug}_{digest}",
            "title_ru": f"Вид на {name}",
            "description_ru": f"Виден ли ориентир «{name}» из окон фасада: координаты и высота из Wikidata, лучи от "
            "фасада на высоте этажей по модели рельефа и зданий. Доля видимой цели не меньше 5%.",
            "group": "view_light",
            "level": "facade",
            "ttl_days": 365,
            "value_schema": VALUE_SCHEMA,
            "tool_hints": [
                {
                    "tool": "view.visibility",
                    "args": {"unit_id": "{unit_id}", "target": "landmark", "landmark": name, "min_share": 0.05},
                    "value_path": "result.visible",
                    "details_paths": {"share": "result.share", "from_floor": "result.from_floor"},
                }
            ],
            "ask_hotelier": {
                "template_ru": f"Видно ли «{name}» из номеров на стороне «{{unit_label}}»? С какого этажа?",
                "fields": {"visible": "boolean", "from_floor": "integer"},
                "value_field": "visible",
            },
            "query": {
                "synonyms_ru": [f"вид на {name.lower()}", name.lower()],
                "default_op": "eq",
                "default_value": True,
            },
            "status": "experimental",
            "created_by": "agent",
        }
    )
