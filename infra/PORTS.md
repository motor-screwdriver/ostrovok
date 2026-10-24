# Порты и переменные

| Сервис | Порт хоста | Внутри сети | Профиль |
|---|---|---|---|
| web (Flutter web, nginx) | 8080 | web:80 | core |
| api | 8000 | api:8000 | core |
| docs (Docusaurus) | 8081 | docs:80 | core |
| tiles (PMTiles, nginx) | 8082 | tiles:8082 | core |
| basemap (растровая подложка, tileserver-gl) | 8083 | basemap:8080 | core |
| mcp-tools | 8100 | mcp-tools:8100 | core |
| worker (health/metrics) | - | worker:9101 | core |
| graphhopper | 8989 | graphhopper:8989 | core |
| otp | 8090 | otp:8080 | full |
| prometheus | 9090 | prometheus:9090 | core |
| grafana | 3000 | grafana:3000 | core |
| eval-metrics (node-exporter textfile) | - | eval-metrics:9100 | core |
| postgres | 55433 | postgres:5432 | core |
| redis | - | redis:6379 | core |
| api-e2e (`make test-e2e`) | 18000 | api-e2e:8000 | e2e |

Все порты хоста привязаны к `127.0.0.1` (переменная `BIND_ADDR`, по умолчанию `127.0.0.1`; `BIND_ADDR=0.0.0.0` открывает их в сеть).
Postgres (`odin`/`odin`) и Grafana (`admin`/`admin`, анонимный просмотр) без внешней защиты, не открывайте их за пределы доверенной сети.

Занято dev-контейнерами (`make dev-db`): postgres 55432, redis 56379.

Переменные: `.env` (из `.env.example`), плюс `GRAFANA_ADMIN_PASSWORD` (по умолчанию admin), `BIND_ADDR`,
`WEB_TARGET` (`prebuilt` — статика из `WEB_DIST`, `built` — Flutter web собирается в образе) и `WEB_DIST` (каталог локальной
сборки Flutter web, по умолчанию плейсхолдер). `make demo` выставляет `WEB_TARGET`/`WEB_DIST` сам.
