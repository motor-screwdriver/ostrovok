"""QU: нормализация, стемминг, правка в одну букву, токены — точные значения на границах."""

import pytest

from odin_api.domain.qu_text import Token, is_swap, normalize, stem, tokenize, translit, within_one_edit


def tok(w: str) -> Token:
    return Token(w, stem(w), "word")


def test_normalize_yo_to_ye_and_strips_diacritics_but_keeps_short_i() -> None:
    assert normalize("  Ёлка   Gràcia ЙОД ") == "елка gracia йод"


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ("море", "море", True),
        ("море", "мор", True),  # удаление в конце
        ("мор", "море", True),  # порядок аргументов не важен
        ("море", "оре", True),  # удаление в начале
        ("море", "море", True),
        ("море", "мире", True),  # замена
        ("море", "мрое", False),  # перестановка — две правки
        ("море", "мо", False),
        ("море", "мирр", False),
        ("", "а", True),
        ("", "", True),
    ],
)
def test_within_one_edit_table(a, b, expected) -> None:
    assert within_one_edit(a, b) is expected


@pytest.mark.parametrize(
    ("word", "expected"),
    [("тихий", "тих"), ("моря", "мор"), ("вид", "вид"), ("дом", "дом"), ("ем", "ем"), ("морем", "мор"), ("ая", "ая")],
)
def test_stem_keeps_at_least_three_letters(word, expected) -> None:
    assert stem(word) == expected


def test_token_matches_fuzzy_only_for_long_words() -> None:
    assert tok("спокойный").matches(tok("спакойный"))  # 9 букв, одна замена
    assert not tok("мир").matches(tok("мер"))  # короткие слова опечаток не прощают
    assert not tok("пляж").matches(tok("пляс"))  # 4 буквы < порога


def test_token_matches_fuzzy_threshold_is_six_letters_inclusive() -> None:
    assert tok("барсел").matches(tok("барсал"))  # ровно 6
    assert not tok("барсл").matches(tok("барсн"))  # 5


def test_token_matches_non_word_kinds_compare_text_exactly() -> None:
    num, sep = Token("10", "10", "num"), Token(",", ",", "sep")

    assert num.matches(Token("10", "10", "num")) and not num.matches(Token("11", "11", "num"))
    assert sep.matches(Token(",", ",", "sep")) and not sep.matches(num)
    assert not num.matches(tok("десять"))


def test_token_matches_swap_of_adjacent_letters_in_four_letter_word() -> None:
    assert tok("мрое").matches(tok("море"))


def test_tokenize_kinds_texts_and_decimal_comma() -> None:
    toks = tokenize("Тихо; до 1,5 км!")

    assert [(t.text, t.kind) for t in toks] == [
        ("тихо", "word"), (",", "sep"), ("до", "word"), ("1.5", "num"), ("км", "word"), (",", "sep")
    ]  # fmt: skip
    assert toks[3].stem == "1,5"
    assert toks[1].stem == ","


def test_tokenize_empty_and_punctuation_only() -> None:
    assert tokenize("") == []
    assert [t.kind for t in tokenize("...")] == ["sep"] * 3


def test_within_one_edit_two_substitutions_including_first_letter_is_false() -> None:
    assert not within_one_edit("аб", "ху")
    assert not within_one_edit("море", "дире")


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ("море", "мрое", True),
        ("abcd", "abdc", True),
        ("abcd", "bacd", True),
        ("abcd", "abxy", False),
        ("abcd", "abcd", False),
        ("abc", "abcd", False),
        ("abcde", "badce", False),  # две перестановки
    ],
)
def test_is_swap_only_single_adjacent_transposition(a, b, expected) -> None:
    assert is_swap(a, b) is expected


def test_tokenize_latin_lookalikes_inside_cyrillic_word_are_fixed() -> None:
    assert [t.text for t in tokenize("тиxо")] == ["тихо"]  # латинская x
    assert [t.text for t in tokenize("sea")] == ["sea"]  # чисто латинское слово не трогаем


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("полчаса пешком", ["30", "минут", "пешком"]),
        ("пять минут", ["5", "минут"]),
        ("час пешком", ["1", "час", "пешком"]),
        ("2 часа", ["2", "часа"]),
        ("часа три", ["1", "часа", "три"]),
        ("пять домов", ["пять", "домов"]),  # число-слово без единицы не превращаем
    ],
)
def test_tokenize_number_words(text, expected) -> None:
    assert [t.text for t in tokenize(text)] == expected


def test_translit_latin_words_to_cyrillic_and_keeps_cyrillic() -> None:
    assert translit("tikhiy nomer, море") == "тихий номер, море"
    assert translit("shch") == "щ"
