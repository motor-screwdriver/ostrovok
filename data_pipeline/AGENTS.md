# AGENTS.md — data_pipeline

Пайплайн данных «О!дин шаг». Запуск: `cd data_pipeline && uv run python -I -m odin_data <этап ...>`.
Этапы идемпотентны (повторный запуск не дублирует строки). Кэш скачанного — `.cache/` (в git не попадает).

Этапы: `download`, `clip`, `osm`, `trees`, `districts`, `hotels`, `flags`, `registry`, `describe`, `buildings`, `units`,
`noise`, `dsm`, `hgt`, `city`, `hut`, `city_extra`, `websites`, `overture`, `media`, `media_extra`, `media_nearby`, `noise_check`, `review_noise`, `labels`, `eval`, `dump`,
`tiles`. Группы: `load` (osm → districts →
hotels → flags → buildings → units → noise → city → overture → describe), `all` (download, clip, load, dsm, hgt, media, media_nearby,
labels, tiles). `HOTEL_LIMIT` (по умолчанию 200 — демо-срез) — сколько отелей берётся; уже загруженные при росте лимита сохраняются;
`BUFFER_M` (500) — радиус обрезки зданий вокруг отеля. Живая БД стека: `DATABASE_URL=postgresql://odin:odin@localhost:55433/odin`.

Аддитивные этапы для живой БД (ничего не удаляют, идемпотентны): `trees` (osm_features kind=tree), `hut` (city_points hut),
`registry` (звёзды/категории в hotel_source_links), `flags` (пометки дубликатов и не-отелей), `describe` (hotels.description),
`buildings`+`units` (привязка, этажность, фасады; id юнитов стабильны), `media` (hotel_media), `city`, `labels`, `eval`,
`city_extra` (city_points: `accident` — ДТП с пешеходами ГУ 2023–2025, `street_parking` — синяя/зелёная зона BSM с ценой,
`car_free_street` — улицы без машин, `beach_status` — флаги/медузы Generalitat по пляжам (и по месяцам),
`ookla_mobile`/`ookla_fixed` — скорость интернета, `cruise_month` — круизные пассажиры Порта Барселоны по месяцам,
`pollen_month` — пыльца CAMS по месяцам; оба несут `props.by_month` для дат поездки), `websites` (главная сайта сети →
страница отеля из OSM/Overture), `media_extra` (галерея отеля на Островке, фото с сайта отеля, Openverse, Flickr при
`FLICKR_API_KEY`; сайт отеля клиент видит через `/media/site` api), `media_nearby` (после `media_extra`: отелям без
фото — ближайшие геофото улицы Commons, в выдаче последними).

## Воспроизведение демо-среза

`make demo-data` печатает порядок. `all` строит БД и файлы до разметки; дальше нужны работающие агенты: поднять стек,
`make seed` (`python -m odin_agents seed` в воркере) — только после него в `feature_values` есть что сверять, поэтому
`eval` и `dump` стоят после seed. Версии источников пишутся в `source_versions`: `osm` = `geofabrik-<дата снимка из заголовка
PBF>` (клип её теряет — sidecar `data/demo/osm/barcelona.osm.json`), Geofabrik качается датированным файлом с проверкой
`.md5`; `city_event` = дата загрузки (метаданные пакета отстают на годы); `catastro_buildings` = дата из метаданных INSPIRE.

## Дамп

`make dump DB_CONTAINER=sys-i-sos-postgres-1` (живой стек): pg_dump живой БД → восстановление во временную БД
`odin_dump_tmp` → `DELETE FROM source_cache WHERE source='hotel_site'` (чужой HTML) → pg_dump временной БД →
`data/demo/odin.dump`, временная БД удаляется. Живая БД не меняется.

## Качество списка отелей

`flags` не удаляет: ключ `exclude` ({reason: duplicate|not_hotel, detail, of}) в `raw` всех записей `hotel_source_links`
отеля. Backend скрывает так: `NOT EXISTS (SELECT 1 FROM hotel_source_links l WHERE l.hotel_id = h.id AND l.raw ? 'exclude')`.
Правила — `domain/hotel_quality.py`: дубликат только у записи без кода реестра (имя+расстояние или тот же адрес); не-отель —
микро-объект реестра без категории, либо запись только из OSM с названием «hostel/residència/casa de…» или без сайта, звёзд и
слова hotel. Новые отели с такими пометками в выборку не попадают.

## Eval

Метки (`labels.csv`, `labels_independent.csv`) имеют `origin`: `independent` (Wikidata P1101 и карточки Островка `ostrovok_card` —
источники, которых система для значений не использует; unit `any` — «хотя бы один фасад»), `same_source` (Catastro, реестр, карта шума — те же источники, что значения), `estimate`, `synthetic`. Точность —
только по `independent` (`odin_eval_accuracy_ratio{kind="independent"}`, NaN без таких меток); остальное — согласованность.
`report.md` пишет размер независимой выборки, интервал Уилсона и откуда независимые метки.
`noise_check` сверяет карту шума с городскими датчиками (`noise_check.md`, `noise_check.prom`, точки `city_points`
`noise_sensor`); `review_noise` — с жалобами гостей в отзывах Островка (`review_noise.md`, `.prom`, контроль —
жалобы на соседей); кэш HTML карточек Островка — `.cache/ostrovok`.

## Что где лежит в БД

| Таблица | Источник | Заметки |
|---|---|---|
| `osm_features` | Geofabrik Cataluña, обрезано до bbox Барселоны | `kind` по `domain/osm_kinds.py`; `kind='sea'` — полигон моря, выведенный из `natural=coastline` |
| `districts` | Open Data BCN `20170706-districtes-barris` | `d:NN` район, `b:NNN` квартал |
| `hotels`, `hotel_source_links` | BCN hotels ∪ OSM ∪ Overture ∪ реестр туризма (Socrata `t2h3-cgys`) | `id = uuid5` от ключа реестра/источника; в `raw` ссылки — stars, категория, места |
| `osm_features` kind=`tree` | OSM natural=tree (этап `trees`) | ~155 тыс. узлов; читает green_shade |
| `city_points` dataset=`hut` | Open Data BCN «Habitatges d'ús turístic» | ~10,7 тыс. лицензий; читает tourist_crowd |
| `buildings` | Catastro INSPIRE (`catastro`: этажи = максимум по частям, год = начало строительства) + OSM с `building:levels`/`height` | буфер `BUFFER_M` вокруг отелей |
| `units` | считаются из контура здания отеля | `hotel` + `facade` (8 сторон), `id = uuid5(hotel, level, side)` |
| `noise_facades` | BCN «Mapa estratègic de soroll 2017», фасады | радиус 120 м вокруг отелей; слои total/traffic/railway/leisure, периоды ld/le/ln/lden |

## Растры (читает geo-tools / view-mcp)

Файлы в `data/demo/rasters/`, оба — Cloud Optimized GeoTIFF, **EPSG:25831**, одна и та же сетка, шаг **2 м**,
охват = bbox Барселоны (+запас) из `bootstrap.Settings.bbox`; блоки 512, DEFLATE, обзорные уровни.

- `dsm.tif` — float32, метры над уровнем моря, nodata = -9999. Рельеф Copernicus GLO-30 (билинейно до 2 м),
  над морем = 0, поверх — крыши зданий Catastro: рельеф под центроидом части + `этажи × 3.2 м`
  (части с 0 этажей — дворы/навесы — не прожигаются; более высокая часть перекрывает низкую).
  Деревья не учитываются; точность — этажи, не реальная высота.
- `sea_mask.tif` — uint8, 1 = море, 0 = суша. Полигон моря строится из береговой линии OSM (вода справа от
  направления линии); та же геометрия лежит в `osm_features` (`kind='sea'`).

Трассировка луча: старт — точка юнита (`units.geom`, фасад смещён наружу на 1 м) на высоте
`DSM(точка) + floor*3.2 + 1.5`; пиксель луча «закрывает», если `DSM > высота луча`; «вид на море» —
луч дошёл до пикселей `sea_mask == 1` без перекрытия.

## Известные упрощения

- Контур здания — только внешнее кольцо, внутренние дворы-колодцы не дают фасадов.
- Этажи Catastro считаем по `numberOfFloorsAboveGround` частей; нет данных — высота OSM, иначе 5 этажей.
- OSM-здания в DSM не прожигаются (Catastro покрывает город целиком).

## Известные ограничения данных

- `year_built` Catastro — год основной постройки участка: у участков, где позже построена башня, он старый (W Barcelona —
  1960 против 2009 по Wikidata). Этажи: максимум по частям участка; если рядом с отелем (≤80 м) части заметно ниже и этажи
  соседних зданий OSM это подтверждают (Hilton Diagonal Mar 25 → 15), берутся этажи рядом. Привязка здания — содержащее,
  иначе ближайшее Catastro в 40 м.
- Фото Commons: только с именем отеля в названии/категории (геометка ≤400 м); у отелей без надёжного фото — пусто.
  Направление съёмки в данных Commons нет.
- Высоты GraphHopper: этап `hgt` кладёт Copernicus GLO-30 как `data/demo/graphhopper/skadi/N41E002.hgt.gz` (SRTMGL1,
  плоская раскладка). Провайдер `skadi` этот файл читает (проверено на изолированном контейнере), но НЕ включён: клип PBF
  (`complete_ways`) тянет длинные дороги далеко за Барселону (до 11°E), и skadi на каждый чужой тайл идёт в сеть
  (S3), офлайн импорт падает (`UnknownHostException`). Чтобы включить: клип без дальних узлов (osmium `--strategy simple`
  или отрезать ways вне bbox) и в `infra/graphhopper/config.yml` `elevation.provider: skadi`, `cache_dir: /gh/skadi`,
  монтирование `./data/demo/graphhopper/skadi:/gh/skadi:ro`; граф пересоберётся.
