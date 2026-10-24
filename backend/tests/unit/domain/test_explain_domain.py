"""Валидатор объяснения (ссылки на наблюдения) и шаблонный фолбэк."""

import pytest

from odin_api.domain.explain import SOURCE_PHRASES, Fact, template, validate_sentences

A, B = "00000000-0000-0000-0000-00000000000a", "00000000-0000-0000-0000-00000000000b"


def sent(text="Тихо.", ids=(A,)):
    return {"text": text, "observation_ids": list(ids)}


def test_validate_sentences_accepts_one_to_three_sentences_with_known_ids():
    out = validate_sentences({"sentences": [sent(), sent("Закат.", (A, B))]}, {A, B})

    assert out is not None
    assert [s.observation_ids for s in out] == [(A,), (A, B)]


@pytest.mark.parametrize(
    "data",
    [
        {"sentences": [sent(ids=("ghost",))]},  # ссылка на несуществующее наблюдение
        {"sentences": [sent(ids=(A, "ghost"))]},  # одна из ссылок чужая
        {"sentences": [sent(ids=())]},  # предложение без ссылки
        {"sentences": [{"text": "Тихо."}]},  # нет поля observation_ids
        {"sentences": [sent(" ")]},  # пустой текст
        {"sentences": [sent("x" * 401)]},  # слишком длинное
        {"sentences": []},
        {"sentences": [sent()] * 4},  # больше трёх
        {"sentences": "text"},
        {},
        None,
    ],
)
def test_validate_sentences_rejects_whole_answer_on_any_violation(data):
    assert validate_sentences(data, {A, B}) is None


def test_template_matched_fact_names_source_value_and_unit():
    fact = Fact("quiet_side", "Тихая сторона", "match", True, details={"db": 47}, unit_label="западный фасад",
                observation_ids=(A,), sources=("bcn_noise_map",))  # fmt: skip

    text, sentences = template([fact])

    assert text == "Тихая сторона: ночью 47 дБ по официальной карте шума (западный фасад)."
    assert sentences[0].observation_ids == (A,)


def test_template_weak_facts_say_where_hotel_falls_short():
    facts = [
        Fact("sea_view", "Вид на море", "mismatch", False, observation_ids=(A,)),
        Fact("pets_allowed", "Можно с питомцами", "conflict", observation_ids=(B,)),
        Fact("walk_to_beach", "Пешком до пляжа", "unknown"),
    ]

    text, sentences = template(facts)

    assert "Не дотягивает: вид на море" in text
    assert "источники расходятся" in text
    assert "Нет данных: Пешком до пляжа." in text
    assert all(s.observation_ids for s in sentences)


def test_template_without_facts_explains_why_list_is_alphabetical():
    text, sentences = template([])

    assert "не нашлось условий" in text and sentences == []


def test_template_numeric_value_uses_unit():
    fact = Fact("walk_to_beach", "Пешком до пляжа", "match", 8, "min", {"distance_m": 600}, observation_ids=(A,),
                sources=("graphhopper",))  # fmt: skip

    text, _ = template([fact])

    assert text.startswith("Пешком до пляжа: 8 мин, 600 м по пешему маршруту")


# SELECT DISTINCT source FROM observations — живая демо-база; новый источник без фразы ловится здесь.
REAL_SOURCES = [
    "astral+dsm_raster", "bcn_noise_map", "bcn_opendata", "bicing_gbfs", "catastro", "dsm_raster", "eea_bathing",
    "graphhopper", "hotelier", "open_meteo", "open_meteo_marine", "open_meteo_archive", "osm", "rules_composite", "tourism_registry", "xvpca",
]  # fmt: skip


@pytest.mark.parametrize("source", REAL_SOURCES)
def test_every_real_source_has_human_phrase(source):
    assert source in SOURCE_PHRASES
    fact = Fact("sunset_view", "Закат", "match", True, observation_ids=(A,), sources=(source,))
    text, _ = template([fact])
    assert f"по {SOURCE_PHRASES[source]}" in text
    assert "источнику" not in text
