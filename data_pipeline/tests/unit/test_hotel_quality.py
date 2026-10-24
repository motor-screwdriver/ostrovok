from odin_data.domain.hotel_quality import Entry, find_flags, is_duplicate, not_hotel


def e(key: str, name: str, x: float = 0.0, **kw: object) -> Entry:
    return Entry(key, name, x, 0.0, **kw)  # type: ignore[arg-type]


def test_osm_only_rename_of_a_registered_hotel_is_a_duplicate() -> None:
    reg = e("a", "Hotel Front Maritim", registry_code="HB-1", has_bcn=True, n_sources=3)
    osm = e("b", "Front Maritim", 30.0, n_sources=2)

    flags = find_flags([osm, reg])

    assert list(flags) == ["b"] and flags["b"].reason == "duplicate" and flags["b"].of == "a"


def test_same_address_is_a_duplicate_even_with_different_names() -> None:
    reg = e("a", "Hotel NH Barcelona del Mar", registry_code="HB-1", address_key="espronceda 6")
    osm = e("b", "Catalonia Barcelona Beach", 50.0, address_key="espronceda 6", has_website=True)

    assert find_flags([reg, osm])["b"].reason == "duplicate"


def test_two_registered_hotels_with_similar_names_are_both_kept() -> None:
    a = e("a", "Hotel Derby", registry_code="HB-1")
    b = e("b", "Hotel Gran Derby Suite", 30.0, registry_code="HB-2")

    assert find_flags([a, b]) == {}
    assert is_duplicate(
        a, b
    )  # имена похожи, но у каждого свой код реестра — дубликатом считается только запись без кода


def test_far_apart_namesakes_are_not_duplicates() -> None:
    assert find_flags([e("a", "Hotel Rialto", registry_code="HB-1"), e("b", "Hotel Rialto", 5000.0)]) == {}


def test_osm_only_hostel_like_names_are_not_hotels() -> None:
    assert not_hotel(e("a", "Residència Erasmus Gràcia", has_website=True)) is not None
    assert not_hotel(e("b", "casa de Chiara")) is not None
    assert not_hotel(e("c", "Bed and Beach")) is not None


def test_osm_only_name_without_hotel_word_survives_with_website_or_stars() -> None:
    assert not_hotel(e("a", "El Palauet Barcelona", has_website=True, has_stars_tag=True)) is None
    assert not_hotel(e("b", "Sensation authentic gracia")) is not None


def test_registered_or_bcn_entries_are_trusted_except_tiny_uncategorised_ones() -> None:
    assert not_hotel(e("a", "Residencia X", registry_code="HB-1", registry_modality="Hotel")) is None
    assert not_hotel(
        e("b", "Ding dong Express", registry_code="HB-2", registry_modality="No aplica", registry_places=2)
    )
    assert (
        not_hotel(
            e("c", "Hotel Boutique La Pau", registry_code="HB-3", registry_modality="No aplica", registry_places=65)
        )
        is None
    )
    assert not_hotel(e("d", "Casa de Prueba", has_bcn=True)) is None


def test_neighbouring_hotels_with_only_weakly_similar_names_are_kept() -> None:
    fuster = e("a", "Hotel Casa Fuster", registry_code="HB-1")
    center = e("b", "Hotel Suites Center Barcelona", 40.0, has_website=True)  # 40 м, сходство имён 0.47

    assert find_flags([fuster, center]) == {}
