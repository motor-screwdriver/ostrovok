<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

#### Надёжность источника

| Источник | Надёжность |
| --- | --- |
| `hotelier` | 0.95 |
| `catastro` | 0.95 |
| `bcn_noise_map` | 0.95 |
| `xvpca` | 0.95 |
| `tourism_registry` | 0.95 |
| `eea_bathing` | 0.9 |
| `generalitat_beaches` | 0.9 |
| `ookla` | 0.7 |
| `port_barcelona` | 0.9 |
| `open_meteo_cams` | 0.75 |
| `open_data_bcn` | 0.9 |
| `bicing_gbfs` | 0.9 |
| `dsm_view` | 0.85 |
| `dsm_raster` | 0.85 |
| `astral+dsm_raster` | 0.85 |
| `bcn_opendata` | 0.9 |
| `geometry` | 0.9 |
| `open_meteo_archive` | 0.8 |
| `open_meteo_marine` | 0.8 |
| `otp` | 0.8 |
| `commons` | 0.7 |
| `mapillary` | 0.7 |
| `graphhopper` | 0.85 |
| `open_meteo` | 0.5 |
| `openaq` | 0.8 |
| `wikidata` | 0.8 |
| `osm` | 0.75 |
| `osm_noise_proxy` | 0.5 |
| `overture` | 0.65 |
| `hotel_website` | 0.6 |
| `hotel_website_quote` | 0.85 |
| `hotel_website_keywords` | 0.55 |
| `provided_text_keywords` | 0.55 |
| `llm_composite` | 0.6 |
| `rooms_facing` | 0.9 |
| `rules_composite` | 0.9 |
| любой другой | 0.6 |

#### Качество метода

| Метод | Качество |
| --- | --- |
| `hotelier` | 1 |
| `official_dataset` | 0.95 |
| `geo_compute` | 0.9 |
| `osm_tag` | 0.8 |
| `text_extract` | 0.7 |
| `composite` | 0.6 |

#### Пороги

| Параметр | Значение |
| --- | --- |
| `conflict_min_confidence` | 0.5 |
| `known_min_confidence` | 0.4 |
| `agreement_cap` | 0.99 |
| `method_priority` | hotelier > official_dataset > geo_compute > osm_tag > text_extract > composite |
