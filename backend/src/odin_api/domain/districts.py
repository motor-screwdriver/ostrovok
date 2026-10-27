"""Русские названия районов и популярных кварталов Барселоны для разбора запросов.

# ponytail: короткая таблица вручную для самых частых названий. Потолок — районы/кварталы,
# которых здесь нет, ищутся только по каталонскому/испанскому названию из districts.name;
# апгрейд — колонка aliases в districts или словарь от data-пайплайна.
"""

from odin_api.domain.models import District
from odin_api.domain.qu_text import normalize

ALIASES: dict[str, tuple[str, ...]] = {
    "ciutat vella": ("старый город", "чиутат велья"),
    "eixample": ("эшампле", "эйшампле", "эшампла"),
    "sants-montjuic": ("сантс", "монжуик"),
    "les corts": ("лес кортс",),
    "sarria-sant gervasi": ("сарья", "сан жерваси"),
    "gracia": ("грасия",),
    "horta-guinardo": ("орта", "гинардо"),
    "nou barris": ("ноу баррис",),
    "sant andreu": ("сант андреу",),
    "sant marti": ("сант март", "сан март"),
    "la barceloneta": ("барселонета",),
    "el raval": ("раваль",),
    "el barri gotic": ("готический квартал", "готика"),
    "sant pere, santa caterina i la ribera": ("борн", "рибера"),
    "el poblenou": ("побленоу", "побле ноу"),
    "el poble-sec": ("побле сек", "поблесек"),
    "sant antoni": ("сант антони", "сан антони"),
    "la vila olimpica del poblenou": ("олимпийская деревня", "вила олимпика"),
    "pedralbes": ("педральбес",),
}


ARTICLES = ("la ", "el ", "les ", "els ", "los ", "las ", "l'")


def with_aliases(districts: list[District]) -> list[District]:
    out = []
    for d in districts:
        key = normalize(d.name)
        bare = next((key[len(a) :] for a in ARTICLES if key.startswith(a)), None)
        extra = (bare,) if bare else ()
        out.append(District(d.code, d.name, (*ALIASES.get(key, ()), *extra)))
    return out
