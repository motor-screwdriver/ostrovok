import shapely

from odin_data.domain.chain_pages import hotel_page
from odin_data.domain.city_stats import BeachReport, beach_summary, daily_pollen_months, severity, visitor_tariff
from odin_data.domain.websites import _named, chain_root, pick_website, root_page, shared_domains
from odin_data.infrastructure import city_extra, city_seasonal

PERSONES = """Numero_expedient,Nom_carrer,Descripcio_tipus_persona,Descripcio_victimitzacio,Longitud_WGS84,Latitud_WGS84
2025S1,Aragó,Conductor,Ferit lleu,2.16,41.39
2025S1,Aragó,Vianant,Ferit greu: hospitalització superior a 24h,2.16,41.39
2025S1,Aragó,Vianant,Ferit lleu,2.16,41.39
2025S2,Balmes,Vianant,Mort,0,0
2025S3,Pujades,Vianant,Ferit lleu,2.19,41.40
"""
TRAMS = """ID_TRAM,UTM_IX,UTM_FX,UTM_IY,UTM_FY,ID_TARIFA,TIPUS_TRAM,ADREÇA,PLACES
7," 431371.2"," 431359.1"," 4582803.6"," 4582803.6",46,AZL,"ROGER DE FLOR, 79",5
8," 431322.3"," 431311.4"," 4582399.1"," 4582420.8",52,VR,"LLUIS EL PIADOS, 9",10
9," 431322.3"," 431311.4"," 4582399.1"," 4582420.8",58,DUM,"X, 1",3
"""
TARIFES = """ID_TARIFA,TIPUS_FRACCIO,TEMPS_MAXIM,IMPORT_FRACCIO
46,1,2,2.5
52,2,20,.2
58,0,30,0
"""


def test_pedestrian_accidents_one_point_per_case_with_worst_victim_first_seen_and_valid_coords() -> None:
    rows = list(city_extra.pedestrian_accidents([(2025, PERSONES)]))

    assert [r[1] for r in rows] == ["2025S1", "2025S3"]  # водитель и нулевые координаты отброшены, дубль схлопнут
    assert '"severity": "serious"' in rows[0][3] and '"pedestrian": "yes"' in rows[0][3]


def test_street_parking_keeps_visitor_zones_with_hourly_price() -> None:
    rows = {r[1]: r for r in city_extra.street_parking(TRAMS, TARIFES)}

    assert set(rows) == {"7", "8"}  # погрузка (DUM) — не парковка
    assert '"visitor": "yes"' in rows["7"][3] and '"price_eur_h": 2.5' in rows["7"][3]
    assert '"visitor": "no"' in rows["8"][3] and '"zone": "green_residents"' in rows["8"][3]
    assert shapely.from_wkb(bytes.fromhex(rows["7"][6])).geom_type == "LineString"


def test_visitor_tariff_and_severity_rules() -> None:
    assert visitor_tariff("VM", {"TIPUS_FRACCIO": "1", "TEMPS_MAXIM": "2", "IMPORT_FRACCIO": "2.75"}) == {
        "zone": "green", "visitor": "yes", "price_eur_h": 2.75, "max_h": 2,
    }  # fmt: skip
    assert visitor_tariff("BUS", None) is None
    assert (severity("Mort"), severity("Ferit greu"), severity(None)) == ("fatal", "serious", "minor")


def _report(month: int, flag: str | None, jelly: bool = False, water: float | None = None) -> BeachReport:
    return BeachReport("p1", "Platja de Llevant", 2026, month, flag, jelly, water, 41.40, 2.21)


def test_beach_summary_counts_only_bathing_season() -> None:
    reports = [_report(7, "green", water=25.0), _report(8, "yellow", jelly=True, water=27.0), _report(8, "green"),
               _report(1, "red"), _report(9, None)]  # fmt: skip

    s = beach_summary(reports)["p1"]

    assert (s["green_pct"], s["yellow_pct"], s["red_pct"]) == (66.7, 33.3, 0.0)  # январский красный не в сезоне
    assert (s["jellyfish_pct"], s["water_c"], s["reports"]) == (25.0, 26.0, 4)


def test_beach_reports_parse_swapped_lat_lon_and_catalan_flags() -> None:
    rec = {"codiplatja": "080193-p1", "platja": "Platja del Fòrum", "coordenada_x": "41.4097", "coordenada_y": "2.2268",
           "estat_data": "15/09/2026T08:41:13.734Z", "estat_bandera": "groga", "temps_maraigua": "25.9",
           "estat_meduses": "Pelagia noctiluca,poques,0-5"}  # fmt: skip

    (r,) = list(city_extra.beach_reports([rec, {"platja": "x", "estat_data": "bad"}]))

    assert (r.lat, r.lon, r.month, r.year, r.flag, r.jellyfish, r.water_c) == (
        41.4097,
        2.2268,
        9,
        2026,
        "yellow",
        True,
        25.9,
    )


def test_chain_homepage_is_replaced_by_hotel_page_from_other_source() -> None:
    sites = ["https://www.cataloniahotels.com/", "http://cataloniahotels.com", "https://hotelmiramar.com/"]
    shared = shared_domains(sites)
    candidates = ["http://cataloniahotels.com", "https://www.cataloniahotels.com/es/hotel/catalonia-park-guell", None]

    assert shared == {"cataloniahotels.com"}
    assert pick_website(candidates, "Hotel Catalonia Park Güell", shared) == candidates[1]
    assert pick_website(
        ["https://www.cataloniahotels.com/es/hotel/catalonia-atenas"], "Catalonia Park Güell", shared
    ) == ("https://www.cataloniahotels.com/es/hotel/catalonia-atenas")  # первый кандидат — не главная: не трогаем
    assert pick_website(["https://hotelmiramar.com/"], "Hotel Miramar", shared) == "https://hotelmiramar.com/"


def test_chain_root_without_hotel_page_stays_and_is_detected() -> None:
    shared = {"nh-hotels.com"}

    assert pick_website(["https://www.nh-hotels.com", "https://www.nh-hotels.com/es"], "NH Sants", shared) == (
        "https://www.nh-hotels.com"
    )
    assert chain_root("https://www.nh-hotels.com/es/", shared) and not chain_root(
        "https://nh-hotels.com/hotel/x", shared
    )
    assert root_page("https://x.com/en/") and not root_page("https://x.com/en/rooms")


def test_camel_case_name_matches_dashed_path() -> None:
    """«ByPillow House» — имя одной суммой, в пути сайта оно через дефис: без сплита страница терялась."""

    assert _named("http://www.bypillow.com/alojamientos/barcelona/house-by-pillow", {"pillow", "house"}) is True
    assert _named("http://www.bypillow.com/alojamientos/barcelona/twenty-by-pillow", {"pillow", "house"}) is False


def test_chain_page_builders_make_hotel_url_from_name() -> None:
    """Реестр дал главную сети: для сетей с прямым шаблоном строим страницу отеля; промах даст 404."""
    shared = {"cataloniahotels.com", "bypillow.com", "nh-hotels.com"}

    assert hotel_page("http://cataloniahotels.com", "Hotel Catalonia Park Putxet", shared) == (
        "https://www.cataloniahotels.com/es/hotel/catalonia-park-putxet"
    )
    assert hotel_page("http://cataloniahotels.com", "Hotel Catalonia Barcelona Plaza", shared) == (
        "https://www.cataloniahotels.com/es/hotel/catalonia-barcelona-plaza"  # «barcelona» в слаге нужен
    )
    assert hotel_page("https://www.bypillow.com/", "Hotel ByPillow Twenty", shared) == (
        "https://www.bypillow.com/alojamientos/hoteles-en-barcelona/twenty-by-pillow"
    )
    assert hotel_page("https://www.nh-hotels.com", "Hotel NH Les Corts", shared) is None  # шаблона нет
    assert hotel_page("https://www.cataloniahotels.com/es/hotel/catalonia-rigoletto", "X", shared) is None
    # старый домен Catalonia со сломанным SSL: страницу отеля строим и с глубокой ссылки
    deep = "http://www.hoteles-catalonia.com/es/nuestros_hoteles/europa/espanya/catalunya/barcelona/x.jsp"
    assert hotel_page(deep, "Hotel Catalonia Park Güell", {"hoteles-catalonia.com"}) == (
        "https://www.cataloniahotels.com/es/hotel/catalonia-park-guell"
    )


def test_premises_keep_active_24h_and_nightlife_only() -> None:
    head = (
        "ID_Global,Nom_Principal_Activitat,Nom_Activitat,Nom_Local,"
        + "SN_Oci_Nocturn,SN_Obert24h,X_UTM_ETRS89,Y_UTM_ETRS89\n"
    )
    rows = [
        "1,Actiu,Supermercats,Super 24,No,Si,431000.0,4582000.0",
        "2,Actiu,Bars especials amb actuació / Bars musicals / Discoteques /PUB,Razz,No,No,431010.0,4582010.0",
        "3,Actiu,Restaurants,Casa,No,No,431020.0,4582020.0",
        "4,Sense activitat Econòmica,Discoteques,Closed,Si,Si,431030.0,4582030.0",
        "5,Actiu,Bars,Bar Nit,Si,No,,",
    ]

    found = {r[1]: r[3] for r in city_extra.premises(head + "\n".join(rows))}

    assert set(found) == {"1", "2"}  # обычный ресторан, закрытое помещение и точка без координат — мимо
    assert '"open24h": "yes"' in found["1"] and '"nightlife": "yes"' in found["2"]


def test_beach_months_split_by_calendar_month() -> None:
    reports = [_report(7, "green"), _report(7, "yellow", jelly=True), _report(8, "red")]

    s = beach_summary(reports)["p1"]

    assert s["green_pct_by_month"][6] == 50.0 and s["green_pct_by_month"][7] == 0.0
    assert s["jellyfish_pct_by_month"][6] == 50.0 and s["green_pct_by_month"][0] is None  # январь — сводок нет


def test_cruise_months_average_years_in_thousands_and_skip_ferries() -> None:
    head = (
        '"MAN Any Servei ID","MAN Mes Servei ID","MAN Mes Any Servei ID",'
        + '"ESC Tipus vaixell DESC","MAN PAR Passatgers"\n'
    )
    y24 = head + '"2024","202407","7","Passatge","300000"\n"2024","202407","7","Transbordadors","90000"\n'
    y25 = head + '"2025","202507","7","Passatge","200000"\n"2025","202501","1","Passatge","50000"\n'

    by_month, years = city_seasonal.cruise_months([y24, y25])

    assert by_month[6] == 250.0 and by_month[0] == 50.0 and by_month[2] is None and years == [2024, 2025]
    (row,) = list(city_seasonal.cruise_rows([y24, y25]))
    assert row[0] == "cruise_month" and '"mean_k": 150.0' in row[3]


def test_pollen_month_mean_of_daily_max_sum() -> None:
    times = ["2024-04-01T00:00", "2024-04-01T12:00", "2024-04-02T00:00", "2025-04-01T00:00"]
    series = {"grass_pollen": [1.0, 5.0, 2.0, 9.0], "olive_pollen": [0.0, 3.0, None, 1.0]}

    months = daily_pollen_months(times, series)

    # 2024-04: дни 8 (5+3) и 2 → 5; 2025-04: 10 → среднее по годам 7.5
    assert months[3] == 7.5 and months[0] is None
