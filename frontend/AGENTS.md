# frontend — Flutter (web + iOS/Android)

Приложение «О!дин шаг»: поиск отелей свободным текстом с объяснением и доказательствами. Дизайн — по мотивам Островка
(палитра и PT Root UI с ostrovok.ru), правила и источники решений — `DESIGN.md`. Токены — `lib/app/theme.dart`,
иконки признаков — `lib/core/icons.dart`. Других цветов и шрифтов в интерфейсе нет.

## Структура
- `lib/api` — dio (ретраи только GET/429/502-504, `retry.dart`), провайдеры, тексты ошибок для людей (`errors.dart`),
  `serializers.dart` (бэкенд шлёт `null` в `details`, built_value их не принимает — плагин выкидывает).
- `lib/core` — форматирование, подписи кодов, сводки значений. `lib/widgets` — статус, шкала уверенности, скелетон, карта.
- `lib/features/{search,hotel,compare,hotelier,catalog,status}` — экраны (`*_providers.dart` + виджеты).
- `packages/api_client` — СГЕНЕРИРОВАН из `contracts/openapi.yaml` (`make gen-api`, нужен docker). Руками не править.
  Имена enum приходят в camelCase (`geoCompute`) — для подписей использовать `snake()`.
- Роуты (go_router, hash-URL в web): `/` (`?q=` запрос), `/reels` (`?q=` — свайп-лента по запросу), `/hotel/:id`, `/compare?ids=`, `/hotelier?hotel=`, `/features/new?request=`.

## Конфигурация (`--dart-define`)
- `API_BASE_URL` — адрес шлюза (nginx web, в проде Caddy перед ним), по умолчанию `http://localhost:8080`; `/` — тот же
  origin, что у страницы (web-сборка). Подложка `/basemap`, фото `/media` (бэкенд отдаёт пути, шлюз кэширует Wikimedia)
  берутся от него же — мобильному приложению хватает одного адреса (`https://hotelness.ru` в `.github/workflows/apk.yml`).
- `BASEMAP_URL` (по умолчанию `/basemap/styles/light/{z}/{x}/{y}{r}.webp`; `{r}` — `@2x` на плотных экранах).
- Сеть: фото — `NetImage` (`lib/widgets/net_image.dart`: дисковый кэш, декод под размер, запасные URL); тайлы — дисковый
  кэш flutter_map. Новые картинки грузить только через `NetImage`, не `Image.network`.

## Команды
**После правок frontend — `make bundle` из корня и коммит `infra/bundles/web.*`**: стек должен подниматься из чистого клона,
и без свежего бандла Flutter соберётся в Docker (минуты). `make -C frontend build-web` пишет хэш исходников в `build/web/.src-hash`.
`make lint` (format + analyze + check_size), `make test` (без golden), `make test-golden`, `make build-web`, `make gen-api`.
Web для compose: `make build-web` -> `WEB_DIST=frontend/build/web` (образ `infra/web`, он же проксирует /api, /tiles).
Без бэкенда: `make fixtures` (сервер на фикстурах, :8001) и `--dart-define=API_BASE_URL=http://localhost:8001`.
Как nginx локально: `python3 tool/dev_server.py 8090` (статика + прокси /api на :8000 + /tiles с Range, без /basemap и /media), сборка с `API_BASE_URL=/`.

## Тесты
unit/widget/screens/golden/contract — `flutter test` (без сети: `test/support/fake_api.dart` подменяет dio-адаптер,
фикстуры — `test/fixtures`, шрифты грузятся реальные). Goldens (тег `golden`) зависят от шрифтового рендера ОС, поэтому вне гейта: `make test-golden`,
обновить — `make test-golden ARGS=--update-goldens` (на той же машине, что и прошлые снимки).
Интеграционный (web, против живого API или `make fixtures`):
`chromedriver --port=4444 &` затем
`flutter drive --driver=test_driver/integration_test.dart --target=integration_test/app_test.dart -d chrome --dart-define=API_BASE_URL=http://localhost:8001`.
chromedriver на машине разработки не установлен, сценарий не прогонялся.

## Известное
- Карта: растр из PMTiles региона, рисует tileserver-gl (сервис `basemap`, стиль Protomaps light, подписи по-русски).
  Векторный PMTiles на клиенте (vector_map_tiles) убран: в headless-Chrome не рисовался, а растр WebP@2x легче и кэшируется шлюзом.
- Android: `make build-apk` / `make run-android` (шлюз `http://10.0.2.2:8080`), проверено на эмуляторе API 36.
- Тексты интерфейса — русские литералы, ARB не используется (одна локаль).
