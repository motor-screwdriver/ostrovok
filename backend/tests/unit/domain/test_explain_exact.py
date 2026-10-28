"""Объяснение: точные формулировки шаблона и границы валидатора цитат."""

import pytest

from odin_api.domain.explain import MAX_SENTENCE_LEN, Fact, template, validate_sentences

IDS = {"o1", "o2", "o3", "o4"}


def item(text: str = "Тихо.", ids: list[str] | None = None) -> dict:
    return {"text": text, "observation_ids": ids or ["o1"]}


@pytest.mark.parametrize("n", [1, 2, 3])
def test_validate_sentences_accepts_one_to_three(n) -> None:
    assert len(validate_sentences({"sentences": [item()] * n}, IDS) or []) == n


@pytest.mark.parametrize("n", [0, 4])
def test_validate_sentences_rejects_zero_and_four(n) -> None:
    assert validate_sentences({"sentences": [item()] * n}, IDS) is None


def test_validate_sentences_length_limit_is_inclusive() -> None:
    assert validate_sentences({"sentences": [item("а" * MAX_SENTENCE_LEN)]}, IDS) is not None
    assert validate_sentences({"sentences": [item("а" * (MAX_SENTENCE_LEN + 1))]}, IDS) is None


def test_validate_sentences_collapses_whitespace_and_keeps_ids() -> None:
    [s] = validate_sentences({"sentences": [item("  Тихо \n  у моря ", ["o1", "o2"])]}, IDS) or []

    assert (s.text, s.observation_ids) == ("Тихо у моря", ("o1", "o2"))


@pytest.mark.parametrize("bad", ["строка", None, 5, [item()], {"sentences": "x"}, {"sentences": ["x"]}])
def test_validate_sentences_garbage_shape_is_rejected_not_raised(bad) -> None:
    assert validate_sentences(bad, IDS) is None


def test_validate_sentences_non_dict_item_with_dict_like_fields_is_rejected() -> None:
    assert validate_sentences({"sentences": [["text", "observation_ids"]]}, IDS) is None


def fact(status="match", **kw) -> Fact:
    base = {"feature_code": "q", "title": "Тихая сторона", "status": status, "observation_ids": ("o1",)}
    return Fact(**{**base, **kw})  # type: ignore[arg-type]


def test_template_matched_fact_sentence_with_source_and_unit_label() -> None:
    f = fact(value=True, sources=("bcn_noise_map",), unit_label="запад", details={"db": 44.0})

    text, [s] = template([f])

    assert text == s.text == "Тихая сторона: ночью 44 дБ по официальной карте шума (запад)."
    assert s.observation_ids == ("o1",)


def test_template_unknown_source_is_named_by_id_and_missing_source_is_omitted() -> None:
    assert template([fact(value=True, sources=("zz",))])[0] == "Тихая сторона: да по источнику zz."
    assert template([fact(value=True)])[0] == "Тихая сторона: да."


def test_template_numeric_match_appends_details_after_value() -> None:
    f = fact(value=120.0, value_unit="m", details={"station": "Jaume"})

    assert template([f])[0] == "Тихая сторона: 120 м, станция Jaume."


@pytest.mark.parametrize(
    ("status", "value", "reason"),
    [
        ("conflict", None, "источники расходятся, уточняем у отеля"),
        ("mismatch", 500.0, "500 м — не то, что просили"),
        ("unknown", None, "данных пока недостаточно"),
    ],
)
def test_template_weak_fact_has_exact_reason(status, value, reason) -> None:
    f = fact(status, value=value, value_unit="m", unit_label="восток")

    assert template([f])[0] == f"Не дотягивает: тихая сторона — {reason} (восток)."


def test_template_weak_fact_without_unit_label_has_no_brackets() -> None:
    assert template([fact("unknown")])[0] == "Не дотягивает: тихая сторона — данных пока недостаточно."


def test_template_match_without_observations_is_silent_not_a_sentence() -> None:
    text, sentences = template([fact(value=True, observation_ids=())])

    assert sentences == [] and text == "Нет данных: Тихая сторона."


def test_template_sentences_and_silent_facts_are_joined_by_single_space() -> None:
    silent = fact(feature_code="z", title="Бассейн", observation_ids=())

    text, _ = template(
        [fact(value=True), fact("mismatch", feature_code="w", title="Пляж", value=5, observation_ids=("o2",)), silent]
    )

    assert text == "Тихая сторона: да. Не дотягивает: пляж — 5 — не то, что просили. Нет данных: Бассейн."


def test_template_several_silent_facts_are_comma_separated() -> None:
    a, b = fact(title="А", observation_ids=()), fact(title="Б", observation_ids=())

    assert template([a, b])[0] == "Нет данных: А, Б."


def test_template_empty_facts_explains_alphabetical_order() -> None:
    assert template([])[0] == "В запросе не нашлось условий из каталога — отели показаны по алфавиту."


def test_template_bool_true_with_details_lists_only_details() -> None:
    f = fact(value=True, details={"distance_m": 120, "crosses_major_road": True})

    assert template([f])[0] == "Тихая сторона: 120 м, через магистраль."


def test_template_map_layer_absent_is_worded_not_zero_db() -> None:
    """«Слой досуга не выделяет фасад» — словами, а не «0 дБ»: ноль — отсутствие источника, не измерение."""
    f = Fact(
        "night_leisure_noise",
        "Шум ночных заведений",
        "match",
        0,
        "dB",
        {"map_layer_absent": True},
        None,
        ("o1",),
        ("bcn_noise_map",),
    )

    text = template([f])[0]
    assert text == "Шум ночных заведений: заведения досуга не шумят на фасад по официальной карте шума."
