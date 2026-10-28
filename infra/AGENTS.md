# infra/

Всё, что поднимает `docker compose` (корневой `docker-compose.yml`). Профили: `core` (демо), `full` (+ OpenTripPlanner).
Порты и переменные: [PORTS.md](PORTS.md).

## Сервисы и их файлы
- `docker/python.Dockerfile` — один образ на Python-модуль (`MODULE=backend|agents|mcp_tools`), нужен `uv.lock`.
- `postgres/initdb/20-restore-demo.sh` — при первом старте пустого тома делает `pg_restore` из `data/demo/odin.dump`
  (нет дампа — пропускает; файл не `PGDMP`, например указатель Git LFS, — падает с понятной ошибкой). Затем `migrate` доводит схему до head. Образ `imresamu/postgis` (arm64; `postgis/postgis` только amd64).
  Сброс: `docker compose down -v`.
- `postgres/refresh-db.sh` — `make demo` и `make prod`: сменился `odin.dump` (sha залитого дампа — `demo-dump.sha` в томе БД)
  — данные заливаются из него заново (старый том после `git pull` получает новые фото и признаки), а аудит LLM/API, геолокации IP и логи поиска/вопросов прода сохраняются.
- `graphhopper/` — GraphHopper 11 (образ `israelhikingmap/graphhopper`, есть arm64). `config.yml`: профили foot (с высотами,
  custom model `foot_elevation`) и car, изохроны, encoded values для path details (`road_class`, `road_environment`).
  Граф строится из `data/demo/osm/barcelona.osm.pbf` при первом старте (~1 мин) в томе `gh-data`; смена PBF/конфига — пересборка
  автоматически (`entrypoint.sh`). Высоты Copernicus GLO-30 (skadi): тайлы `data/demo/graphhopper/skadi/N41E00{1,2}.hgt.gz` кладутся в кэш, импорт офлайн (паромы из клипа PBF вырезаны).
  Проверка: `curl 'localhost:8989/route?profile=foot&point=41.4036,2.1744&point=41.4145,2.1527&elevation=true&details=road_class'`.
- `otp/` — OpenTripPlanner 2.6, профиль `full`. GTFS: открытый FGC (`otp/fetch-gtfs.sh` -> `infra/.cache/gtfs/fgc.zip`; Renfe
  по прежней ссылке отдаёт 404, TMB требует ключ). Граф строится на каждом старте (~2 мин, до 3 ГБ), GraphQL: `/otp/gtfs/v1`.
- `tiles/` — nginx раздаёт `data/demo/tiles/*.pmtiles` по `/tiles/<имя>.pmtiles` (Range + CORS). Стиль карты — в
  `tiles/tileserver/light.json` (сервис `basemap`, :8083). Память `basemap` держат пулы рендереров tileserver-gl:
  в `tileserver/config.json` они урезаны (`min/maxRendererPoolSizes`), по умолчанию 14 рендереров занимают ~700 МиБ.
- `web/` — nginx, единый шлюз web и мобильного приложения: статика Flutter + прокси `/api/`, `/health` -> api, `/tiles/`, `/basemap/`, `/media/` (Wikimedia). Два пути сборки образа (`WEB_TARGET`):
  `prebuilt` — локальный `make -C frontend build-web` и `WEB_DIST=frontend/build/web`; `built` — стадия сборки (debian + Flutter из git-тега 3.47.7)
  собирает web в образе (flutter на хосте не нужен). `make demo` выбирает сам. Статика: `no-cache` (ETag), имена файлов Flutter не
  хэшируются; сжата при сборке (`precompress.sh`, gzip_static), CanvasKit локальный (`--no-web-resources-cdn`). Дисковые кэши в томе
  `web-cache`: тайлы подложки и фото — на год (первый рендер тайла ~0,5 с, дальше с диска), GET API (отель, каталог, районы,
  сравнение) — 5 с + stale при падении api. Заголовок `X-Cache` (MISS/HIT/STALE) показывает, откуда ответ.
  `infra/warm.sh` (`make warm`, вызывается из `make prod`) прогревает фото и тайлы z11–15 @2x: ~1100 адресов, ~1,5 мин.
- `check-data.sh` — `make check-data`: файлы `data/demo` из Git LFS не указатели. `smoke.sh` — `make smoke`: 5 примеров-чипов через `/api/v1/search`.
- docs — nginx со статикой `docs/build` (том). `make docs-site`: свежая сборка → бандл → `npm` → `docker build --target site -o docs/build docs`.
- Бандлы (`infra/bundle.sh`, `infra/bundles/*.tar.gz` в LFS): готовые сборки web и docs с хэшем содержимого исходников.
  `make web`/`make docs-site` распаковывают бандл, только если хэш совпал (иначе собирают). После правок `frontend/` или
  `docs/` — `make bundle` и коммит бандла вместе с ними, иначе чистый `make demo` будет собирать Flutter в Docker (минуты).
- GraphHopper: готовый граф `data/demo/graphhopper/graph-cache.tar.gz` (LFS) с отпечатком PBF+конфиг+версия; не совпал —
  импорт при старте. Сменили PBF или `infra/graphhopper/config.yml` — `make gh-graph` после импорта.
- Python-образы: общий cache mount uv на все модули, healthcheck на python (curl в образах нет). Healthcheck'и с
  `start_interval: 1s`: `--wait` и `depends_on: service_healthy` не ждут по 10 с на каждом звене.
- `caddy/Caddyfile` + `docker-compose.prod.yml` — прод-надстройка для `make prod`: Caddy единственный
  публичный вход (:80/:443, авто-HTTPS Let's Encrypt для `DOMAIN` из `.env`), rest-сервисы остаются на
  localhost и доступны через внутреннюю сеть (`reverse_proxy web:80`). `make prod` поднимает минимальный
  стек (без docs/prometheus/grafana/otp), Flutter web собирается в образе (`WEB_TARGET=built`).
- `prometheus/prometheus.yml` — scrape api, worker, mcp-tools и `eval-metrics` (node-exporter с textfile-коллектором на
  `data/labels/*.prom`: метрики `odin_eval_accuracy_ratio{kind}`, `odin_eval_labels_total{kind}`, `odin_eval_covered_total{kind}` (kind: `independent` —
  главная, может быть пустой; `same_source` — самопроверка; `estimate`; `synthetic`), `odin_eval_coverage_ratio`,
  `odin_eval_conflict_ratio`, `odin_eval_hotelier_question_ratio`).
- `grafana/` — datasource и дашборды подхватываются из `provisioning/` и `dashboards/*.json` без ручной настройки.

## Как добавить
- Дашборд: положите JSON в `grafana/dashboards/` (datasource `{"type":"prometheus","uid":"prometheus"}`), перезапуск не нужен (подхват ~30 с).
  Аудит LLM — datasource `postgres` (`llm_audit` — строка на вызов, `request_audit` — запросы API, `client_geo` —
  геолокация IP, `source_cache`/`llm_quota` — окно 24 ч); на проде LLM live, ключ — секрет GitHub `CLOUDRU_API_KEY`;
  SQL панелей `llm-usage.json` проверяет `agents/tests/integration/test_shared_quota.py`.
- На проде Grafana и Prometheus тоже подняты: Grafana по `https://<DOMAIN>/grafana/` за basic auth Caddy
  (`GRAFANA_USER`/`GRAFANA_PASSWORD_HASH` в `.env` сервера, иначе пароль команды из Caddyfile).
- Сервис: блок в `docker-compose.yml` с `profiles`, `healthcheck`, `restart: unless-stopped`, `mem_limit`; порт — в PORTS.md, привязка `${BIND_ADDR:-127.0.0.1}:порт:порт`.
- Нативные healthcheck для nginx/alpine используют `127.0.0.1`, не `localhost` (IPv6).
