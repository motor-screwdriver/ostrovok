<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

| Инструмент | Метод | Что считает |
| --- | --- | --- |
| `geo.nearest` | `geo_compute` | Ближайший объект по фильтру в радиусе (по прямой) |
| `geo.count_within` | `geo_compute` | Число объектов по фильтру в радиусе |
| `geo.density` | `geo_compute` | Плотность объектов на км² в радиусе |
| `geo.distance_to_point` | `geo_compute` | Расстояние по прямой и азимут до точки. Каталогом не используется: признаки расстояний считаются через geo.nearest/route.walk_route; инструмент нужен агентам для произвольных точек (ориентиры, адрес отельера). |
| `geo.in_zone` | `geo_compute` | Попадает ли юнит в зону (район, пешеходная зона, полигон слоя) |
| `geo.road_access` | `geo_compute` | Можно ли подъехать на машине ко входу. Вход определяется по улице из адреса отеля (иначе — ближайшая дорожная улица OSM без footway/cycleway/steps); car_access=false, если это pedestrian или закрытая для авто улица (motor_vehicle/vehicle/access = no\|private\|delivery), null — дорожных улиц рядом нет. |
| `geo.nearest_open` | `geo_compute` | Ближайший объект, открытый в заданное время по opening_hours (24/7, через полночь) |
| `route.walk_route` | `geo_compute` | Пеший маршрут до точки или до ближайшего объекта по фильтру |
| `route.isochrone` | `geo_compute` | Изохрона пешком/на машине |
| `route.transit_trip` | `geo_compute` | Поездка на общественном транспорте (OTP или предрассчитанный кэш) |
| `view.visibility` | `geo_compute` | Доля цели в секторе обзора фасада (±60° от нормали) по этажам. target=sea\|landmark\|azimuth_sector. Для hotel-юнита считается по всем фасадам и возвращается лучший. |
| `view.sun_events` | `geo_compute` | Видимость заката/рассвета с фасада по месяцам (азимут солнца + открытость горизонта) |
| `view.sky_openness` | `geo_compute` | Открытость неба (полусфера перед фасадом) и отношение высоты зданий напротив к ширине улицы без учёта собственного здания; hotel-юнит — самый светлый фасад. Один вызов кормит daylight и street_canyon |
| `noise.facade_noise` | `official_dataset` | Официальная стратегическая карта шума Барселоны по фасадам (ближайший фасадный отрезок) |
| `noise.noise_proxy` | `geo_compute` | Оценка шума по OSM (класс ближайших дорог, ж/д, бары), без официальной карты |
| `env.climate_monthly` | `official_dataset` | Температура, солнечные дни, осадки по месяцам (Open-Meteo Archive, 10 лет) |
| `env.sea_temp_monthly` | `official_dataset` | Температура моря по месяцам и месяцы выше порога (Open-Meteo Marine) |
| `env.air_quality` | `official_dataset` | Качество воздуха у отеля из одного источника. source=xvpca\|openaq\|open_meteo |
| `env.bathing_water` | `official_dataset` | Класс качества воды на ближайшем месте купания EEA в 5 км за самый свежий доступный сезон (season, evidence.season_age_years/outdated). Нет места купания рядом — quality=null. |
| `city.construction_near` | `official_dataset` | Действующие разрешения на строительные работы в радиусе |
| `city.events_near` | `official_dataset` | События (агенда BCN) в радиусе и в даты |
| `city.tourism_intensity` | `official_dataset` | Туристическая интенсивность вокруг отеля: плотность туристических квартир (HUT, слой city:hut) в 500 м, пороги 50/150/400 на км². Слой не загружен — source_unavailable. |
| `city.wifi_hotspots` | `official_dataset` | Точки городского Wi-Fi рядом |
| `city.bike_share` | `official_dataset` | Станции Bicing рядом (GBFS) |
| `city.cell_coverage` | `official_dataset` | Вышки 4G/5G рядом (OpenCellID, нужен ключ; без ключа — source_unavailable) |
| `city.ev_chargers` | `geo_compute` | EV-зарядка рядом (OSM+OCM) |
| `knowledge.building_facts` | `official_dataset` | Этажность, год постройки, высота (Catastro; source=osm — из тегов building:levels) |
| `knowledge.hotel_tags` | `osm_tag` | Теги отеля в OSM (stars, wheelchair, internet_access, dog, swimming_pool, ...) |
| `knowledge.registry_record` | `official_dataset` | Запись реестра туризма Каталонии (официальная категория, число мест) |
| `knowledge.wikidata_near` | `official_dataset` | Объекты Wikidata рядом (памятники, архитектор, стиль, год). Каталогом пока не используется: данные неполные (у большинства отелей нет P84/P149), для building_history нужна цитата сайта; инструмент оставлен для отельера и UI. |
| `knowledge.commons_photos` | `official_dataset` | Фото с геометками Wikimedia Commons рядом (признак facade_photos: radius_m=25 — снимки самого здания) |
| `knowledge.street_images` | `official_dataset` | Уличные панорамы Mapillary (нужен MAPILLARY_CLIENT_TOKEN; без него source_unavailable). Каталогом не используется: бесплатного ключа нет, а Commons покрывает facade_photos. |
| `text.fetch_hotel_text` | `text_extract` | Страница сайта отеля (website), с robots.txt, rate limit и кэшем. path выбирает страницу того же сайта, links дают доступные ссылки |
| `text.extract` | `text_extract` | Извлекает значения признаков из текста отеля с ДОСЛОВНОЙ цитатой. Цитата, которой нет в тексте (после нормализации Unicode/пробелов/регистра/кавычек), отбрасывается. Повышенное доверие hotel_website_quote требует точной цитаты, проверки утверждения/условий и URL фактически загруженной страницы того же официального сайта. Сейчас строгий валидатор реализован для breakfast; остальные кандидаты остаются в категории *_keywords. Проверки, контекст, URL и document_sha256 передаются в необязательном объекте evidence. Пока нет доказательства происхождения (включая legacy HTTP-кэш), доверие не повышается. |
