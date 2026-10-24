import pytest

from odin_mcp.domain.quotes import keep_verified, quote_in_text

TEXT = "Hotel Mar: «Piscina en la azotea» con vistas. Se admiten  mascotas pequeñas."


@pytest.mark.parametrize(
    ("quote", "ok"),
    [
        ("Piscina en la azotea", True),
        ("PISCINA EN LA AZOTEA", True),  # регистр
        ('"Piscina en la azotea"', True),  # тип кавычек
        ("“Piscina en la azotea”", True),
        ("vistas. Se admiten mascotas", True),  # неразрывный и двойной пробел
        ("se admiten perros grandes", False),  # нет в тексте
        ("", False),
        ("   ", False),
        (TEXT + " и ещё", False),  # длиннее текста
    ],
)
def test_quote_in_text(quote, ok):
    assert quote_in_text(quote, TEXT) is ok


def test_keep_verified_drops_bad_and_missing_quotes():
    items = [
        {"feature_code": "pool", "value": True, "quote": "piscina en la azotea"},
        {"feature_code": "pets_allowed", "value": True, "quote": "perros bienvenidos"},
        {"feature_code": "breakfast", "value": True},
    ]
    kept, dropped = keep_verified(items, TEXT)
    assert [k["feature_code"] for k in kept] == ["pool"]
    assert dropped == 2
