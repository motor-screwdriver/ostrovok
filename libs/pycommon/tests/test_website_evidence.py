import pytest

from odin_common.breakfast_claim import claim_check
from odin_common.website_evidence import make_proof, same_website, valid_proof

URL = "https://hotel.test/services"


def proof(text, quote=None, value=True, **kwargs):
    return make_proof(
        text,
        text if quote is None else quote,
        value,
        {"url": URL, "website": "https://hotel.test/", "requested_url": URL, **kwargs},
    )


@pytest.mark.parametrize(
    "text",
    [
        "Breakfast is served daily from 7:30 to 10:30.",
        "We serve continental breakfast in our hotel.",
        "Предлагаем завтрак ежедневно с 8 до 11.",
        "El desayuno está disponible.",
        "Empieza tu día en nuestro hotel con un variado desayuno buffet que incluye fruta.",
    ],
)
def test_explicit_quoted_service_produces_verifiable_proof(text):
    got = proof(text)
    assert got and got["quote"] == text and got["context"] == text
    assert got["quote_start"] == 0 and got["quote_end"] == len(text)
    assert valid_proof(got, "breakfast", True, text, URL)


@pytest.mark.parametrize(
    "text",
    [
        "Our hotel does not serve breakfast.",
        "Breakfast is not available.",
        "No ofrecemos desayuno.",
        "Завтрак не подаётся.",
    ],
)
def test_negation_supports_false_and_never_supports_true(text):
    assert proof(text, value=False)
    assert not proof(text, value=True)
    assert claim_check(text, text, True)[0] == "wrong_value"


@pytest.mark.parametrize(
    ("text", "quote"),
    [
        ("Breakfast buffet", "Breakfast buffet"),
        ("Other hotels serve breakfast.", "Other hotels serve breakfast."),
        ("Our hotel does not serve breakfast in the room.", "Our hotel does not serve breakfast in the room."),
        ("Breakfast is served from May to September.", "Breakfast is served from May to September."),
        ("Breakfast is not available for children.", "Breakfast is not available for children."),
        ("Breakfast is not included in the room rate.", "Breakfast is not included in the room rate."),
        ("Breakfast is served only on weekends.", "Breakfast is served only on weekends."),
        ("Breakfast is served in the nearby café.", "Breakfast is served in the nearby café."),
        ("Breakfast is served daily. Only for suite guests.", "Breakfast is served daily."),
        ("Breakfast is served daily.\nOnly for suite guests.", "Breakfast is served daily."),
        ("Breakfast is served daily.", "breakfast is served daily."),
        ("Breakfast is served daily.", "Breakfast"),
        ("We do not serve breakfast.", "serve breakfast"),
        ("No dining service.", "Breakfast is served daily."),
        ("Breakfast is served daily.", ""),
    ],
)
def test_mentions_omitted_conditions_and_missing_or_false_quotes_cannot_raise_trust(text, quote):
    assert not proof(text, quote)


def test_conflicting_page_cannot_be_promoted_by_selecting_one_paragraph():
    text = "Breakfast is served daily.\nOur hotel does not serve breakfast."
    for quote, value in [("Breakfast is served daily.", True), ("Our hotel does not serve breakfast.", False)]:
        assert claim_check(text, quote, value)[0] == "contradiction"
        assert not proof(text, quote, value)


@pytest.mark.parametrize(
    "url",
    [
        "https://evil.test/",
        "https://hotel.test.evil.test/",
        "https://hotel.test@evil.test/",
        "file:///hotel.test/",
        "https://hotel.test:8443/",
        "//hotel.test/",
    ],
)
def test_source_url_must_belong_to_used_official_website(url):
    assert not same_website(url, "https://hotel.test/")
    assert not make_proof(
        "Breakfast is served daily.",
        "Breakfast is served daily.",
        True,
        {"url": url, "website": "https://hotel.test/", "requested_url": URL},
    )


def test_tampered_proof_is_rejected():
    text = "Breakfast is served daily."
    got = proof(text)
    assert not valid_proof(got, "breakfast", False, text, URL)
    assert not valid_proof(got, "breakfast", True, text, "https://evil.test/")
    assert not valid_proof({**got, "context": "We do not serve breakfast."}, "breakfast", True, text, URL)
    assert not valid_proof({**got, "document_sha256": "invalid"}, "breakfast", True, text, URL)
