from odin_data.domain.media_match import Photo, pick, score
from odin_data.infrastructure import flickr, openverse, ostrovok, site_images
from odin_data.interface.stage_media_extra import _replace_where

HOTEL, LAT, LON = "Hotel Arts Barcelona", 41.3869, 2.1964


def test_openverse_parse_keeps_photos_with_license_and_flickr_preview() -> None:
    doc = {"results": [
        {"url": "https://live.staticflickr.com/3894/1_ab_b.jpg", "title": "Hotel Arts Barcelona", "license": "by-sa",
         "license_version": "2.0", "creator": "jo", "tags": [{"name": "hotel"}, {"name": "barcelona"}]},
        {"url": "https://example.org/doc.pdf", "title": "x", "license": "cc0"},
    ]}  # fmt: skip

    (p,) = openverse.parse(doc)

    assert (p.thumb_url, p.license, p.author, p.via) == (
        "https://live.staticflickr.com/3894/1_ab_z.jpg",
        "CC BY-SA 2.0",
        "jo",
        "openverse",
    )
    assert openverse.license_name("cc0", None) == "CC0" and openverse.license_name("pdm", "1.0") == "Public domain"


def test_openverse_photo_needs_full_name_hotel_and_barcelona() -> None:
    def ov(title: str, tags: tuple[str, ...] = ()) -> Photo:
        return Photo("u", None, title, None, None, categories=tags, via="openverse")

    assert score(ov("Sofa Hotel Arts- Barcelona"), HOTEL, LAT, LON) == 1.5
    assert score(ov("Arts", ("hotel", "barcelona")), HOTEL, LAT, LON) == 1.5
    assert score(ov("Hotel Arts Fensterblick"), HOTEL, LAT, LON) == 0.0  # нет Barcelona
    assert score(ov("Arts district Barcelona"), HOTEL, LAT, LON) == 0.0  # нет «hotel»


def test_flickr_parse_reads_geo_and_drops_zero_coords() -> None:
    doc = {"stat": "ok", "photos": {"photo": [
        {"url_l": "https://live.staticflickr.com/1/a_b.jpg", "url_z": "https://live.staticflickr.com/1/a_z.jpg",
         "title": "Hotel Arts", "license": "4", "ownername": "ann", "latitude": "41.3869", "longitude": "2.1965",
         "tags": "hotel arts", "description": {"_content": ""}},
        {"url_z": "https://live.staticflickr.com/2/b_z.jpg", "title": "x", "license": "9",
         "latitude": 0, "longitude": 0},
    ]}}  # fmt: skip

    a, b = flickr.parse(doc)

    assert (a.license, a.lat, a.via) == ("CC BY 2.0", 41.3869, "flickr") and (b.lat, b.license) == (None, "CC0")
    assert pick([a, b], HOTEL, LAT, LON) == [a]  # рядом и с именем; без геометки и имени — мимо


def test_site_page_images_reads_meta_and_json_ld_without_logos() -> None:
    html = """<meta property="og:image" content="/img/facade.jpg?w=1200&amp;h=630">
    <meta name="twitter:image" content="https://cdn.hotel.example/logo-white.jpg">
    <script type="application/ld+json">{"@type": "Hotel", "image": ["https://cdn.hotel.example/pool.webp",
      {"url": "https://cdn.hotel.example/room.jpg"}, "https://cdn.hotel.example/badge.png"]}</script>"""

    assert site_images.page_images(html, "https://hotel.example/es/") == [
        "https://hotel.example/img/facade.jpg?w=1200&h=630",
        "https://cdn.hotel.example/pool.webp",
        "https://cdn.hotel.example/room.jpg",
    ]


def test_official_site_photo_is_trusted() -> None:
    assert score(Photo("u", "u", "x", None, "hotel.example", via="website"), HOTEL, LAT, LON) == 3.0


def test_gallery_link_and_large_images_without_thumbnails() -> None:
    home = '<a href="/es/galeria-de-fotos">Galería</a><a href="https://other.example/gallery">x</a>'
    page = """<img src="/wp-content/uploads/2024/05/lobby-150x150.jpg">
    <img data-src="/wp-content/uploads/2024/05/pool.jpg" alt="Piscina">
    <img srcset="/img/room-480.webp 480w, /img/room-1600.webp 1600w">
    <a href="/img/terrace.jpeg">Terraza</a><img src="/img/mapa-hotel.jpg"><img src="/img/thumb_bar.jpg">"""

    assert site_images.gallery_link(home, "https://hotel.example/es/") == "https://hotel.example/es/galeria-de-fotos"
    assert site_images.gallery_images(page, "https://hotel.example/es/galeria-de-fotos") == [
        "https://hotel.example/wp-content/uploads/2024/05/pool.jpg",
        "https://hotel.example/img/terrace.jpeg",
        "https://hotel.example/img/room-1600.webp",
    ]


def test_scene7_cdn_images_without_extension_are_photos_and_crops_dedupe() -> None:
    """IHG/Marriott держат фото в Scene7 («/is/image/…-2x1») без расширения: кропы — одна фотография."""
    page = """<img class="hero" src="https://digital.ihg.com/is/image/ihg/hotel-indigo-barcelona-10114277382-16x5">
    <img src="https://digital.ihg.com/is/image/ihg/hotel-indigo-barcelona-10114276908-2x1?wid=1100">
    <img src="https://digital.ihg.com/is/image/ihg/hotel-indigo-barcelona-10114276908-4x3?wid=1100">
    <img src="https://digital.ihg.com/is/image/ihg/hotel-indigo-barcelona-10114276908-original">
    <img src="https://digital.ihg.com/is/image/ihg/hotel-indigo-logo-1?fmt=png-alpha">
    <img src="https://digital.ihg.com/is/image/ihg/ihg-bpg-lockup-footer-es-168x81?fmt=png-alpha">
    <img src="https://digital.ihg.com/is/image/ihg/Stays?fmt=png-alpha">"""

    assert site_images.gallery_images(page, "https://www.ihg.com/hotel/x") == [
        "https://digital.ihg.com/is/image/ihg/hotel-indigo-barcelona-10114277382-16x5",
        "https://digital.ihg.com/is/image/ihg/hotel-indigo-barcelona-10114276908-original",
    ]


def test_replace_where_keeps_rows_of_hotels_without_new_photos() -> None:
    """Transient-сбой или пустая страница (JS-оболочка) не должны стирать собранные фото отеля."""
    where, params = _replace_where({"website": ["h1", "h2"], "openverse": []})

    assert where == "source = ANY(%s) AND NOT ((source = %s AND hotel_id = ANY(%s)))"
    assert params == ["hotel_website", ["h1", "h2"]]
    assert _replace_where({"website": []}) == ("source = ANY(%s)", [])


def test_ostrovok_gallery_keeps_order_sizes_and_is_trusted() -> None:
    img = '{{"amenityId":0,"height":9,"width":6,"category":"{}","categoryEnum":6,"tmpl":"https://cdn.ostrovok.ru/t/{{size}}/content/{}.jpeg"}}'
    page = "".join(img.format(c, h) for c, h in (("Exterior", "b2"), ("Lobby", "a1"), ("Exterior", "b2")))

    photos = ostrovok.parse_gallery(page, "Островок: Arts")

    assert [p.thumb_url for p in photos] == ["https://cdn.ostrovok.ru/t/640x400/content/b2.jpeg",
                                             "https://cdn.ostrovok.ru/t/640x400/content/a1.jpeg"]  # fmt: skip
    assert photos[0].url.endswith("/t/1024x768/content/b2.jpeg")
    assert pick(photos, HOTEL, LAT, LON) == photos  # имя сверено при поиске; порядок галереи сохранён


def test_ostrovok_match_needs_full_name_or_address() -> None:
    def hit(name: str, address: str = "", region: str = "Barcelona") -> dict[str, str]:
        return {"hotel_name": name, "hotel_address": address, "region_name_en": region}

    assert ostrovok.matches("Catalonia Barcelona Beach", None, hit("Отель Сatalonia Barcelona Beach"))  # кириллица
    assert ostrovok.matches("Hotel Brummel", "C Nou de la Rambla 174", hit("Hotel Brummell", "Nou de la Rambla 174"))
    assert not ostrovok.matches("Hotel Brummel", None, hit("Hotel Brummell"))  # одно слово — только с адресом
    renamed = hit("Отель Сatalonia Barcelona Beach", "Espronceda, 6, Барселона")  # тот же дом
    assert ostrovok.matches("Hotel NH Barcelona del Mar", "Carrer d'Espronceda 6", renamed)
    assert not ostrovok.matches("Hotel NH Diagonal Center", "C Àlaba 94*96", hit("NH Barcelona Diagonal Poblenou",
                                                                                  "Avinguda Diagonal 205"))  # fmt: skip
    assert not ostrovok.matches("Hotel Arts Barcelona", None, hit("Hotel Arts Barcelona", region="Sitges"))
    assert ostrovok.same_address("Av Paral·lel 57*59", "Avinguda del Paral.lel, 57-59, Барселона")
    assert ostrovok.same_address("C Equador 20", "Carrer de l'Ecuador, 20") and ostrovok.same_address(
        "Carrer la Rambla 44", "La Rambla, 44 - Colon, 2")  # fmt: skip
