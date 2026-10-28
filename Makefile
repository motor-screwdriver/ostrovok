# Единая точка входа. Модули: свои Makefile с целями lint / test-unit / test-int / test-contract / test-mut.
PY_MODULES := libs/pycommon backend agents mcp_tools data_pipeline
COMPOSE := docker compose
PROD_FILES := -f docker-compose.yml -f docker-compose.prod.yml
# OTP с метро/автобусами TMB — только если infra/otp/fetch-gtfs.sh скачал GTFS по ключу developer.tmb.cat
OTP_FILES := $(if $(wildcard infra/.cache/gtfs/tmb.zip),-f docker-compose.yml -f docker-compose.tmb.yml)
# Прод-стек: приложение + prometheus/grafana для аудита (без docs/otp — тяжело и не нужно гостям).
# graphhopper нужен гео-фишкам (прогулки/изохроны); caddy — единственный публичный вход (80/443).
PROD_SERVICES := postgres redis api worker mcp-tools graphhopper tiles basemap web prometheus grafana caddy
PYTHON := uv run -q --project libs/pycommon python
# Гейт перед push (.githooks/pre-push): включается при любом make, если свой hooksPath не задан
$(shell git config core.hooksPath >/dev/null 2>&1 || git config core.hooksPath .githooks 2>/dev/null)

.PHONY: help warm bundle docs-site gh-graph demo demo-full up down clean logs dev-db dev-db-down contracts lint test test-unit test-int \
        test-contract test-e2e e2e-down test-mut eval data frontend-lint frontend-test docs web check-data smoke demo-smoke \
        prod prod-down prod-logs

help:
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | awk -F':.*?## ' '{printf "  %-16s %s\n", $$1, $$2}'

WEB_DIST = $$(test -f frontend/build/web/index.html && echo frontend/build/web || echo infra/web/placeholder)
# prebuilt — локальная сборка (быстро); built — Flutter web собирается в образе web (infra/web/Dockerfile), flutter на хосте не нужен
WEB_TARGET = $$(test -f frontend/build/web/index.html && echo prebuilt || echo built)

check-data: ## Проверить, что демо-данные из Git LFS скачаны (не указатели)
	@bash infra/check-data.sh

web: ## Статика Flutter web: свежая сборка -> бандл infra/bundles (секунды) -> локальный flutter -> сборка в образе web
	@infra/bundle.sh fresh web || infra/bundle.sh unpack web || \
	  if command -v flutter >/dev/null; then $(MAKE) -C frontend build-web; \
	  else rm -rf frontend/build/web; echo "web: бандл не от текущих исходников, flutter нет — Flutter соберётся в образе (долго)"; fi

docs-site: ## Статика документации для сервиса docs: свежая -> бандл -> npm -> сборка в Docker
	@infra/bundle.sh fresh docs || infra/bundle.sh unpack docs || \
	  { if command -v npm >/dev/null; then $(MAKE) -C docs build; else docker build -q --target site -o docs/build docs; fi \
	    && infra/bundle.sh hash docs > docs/build/.src-hash; }

bundle: web docs-site ## Обновить бандлы web и docs (коммитить вместе с правками frontend/ и docs/)
	@infra/bundle.sh pack web && infra/bundle.sh pack docs

smoke: ## Смоук-поиск по примерам из чипов (заодно прогрев метрик Grafana)
	@bash infra/smoke.sh

demo-smoke: ## Автопроверка после запуска: поиск с фолбэками, иначе только healthchecks compose
	@enabled=$$($(COMPOSE) exec -T api python -c 'from odin_common.llm.policy import fallback_enabled; print(int(fallback_enabled()))') || exit $$?; \
	  if [ "$$enabled" = 1 ]; then \
	    $(MAKE) --no-print-directory smoke; \
	  else \
	    echo "LLM-фолбэки отключены: сервисы готовы; автоматический смоук-поиск пропущен."; \
	    echo "Проверить поиск отдельно (расходует квоту LLM): make smoke"; \
	  fi

demo: check-data web docs-site ## Поднять демо (включая воркер агентов); смоук-поиск, если включены LLM-фолбэки
	@test -f .env || cp .env.example .env
	COMPOSE="$(COMPOSE)" infra/postgres/refresh-db.sh  # старый том после git pull: новый дамп → данные
	WEB_TARGET=$(WEB_TARGET) WEB_DIST=$(WEB_DIST) $(COMPOSE) --profile core --profile collection up -d --build --wait
	@$(MAKE) --no-print-directory demo-smoke
	@echo "Приложение: http://localhost:8080  Документация: http://localhost:8081"
	@echo "Swagger: http://localhost:8000/docs  Grafana: http://localhost:3000"

demo-full: check-data web docs-site ## То же + OpenTripPlanner
	@test -f .env || cp .env.example .env
	COMPOSE="$(COMPOSE)" infra/postgres/refresh-db.sh  # старый том после git pull: новый дамп → данные
	WEB_TARGET=$(WEB_TARGET) WEB_DIST=$(WEB_DIST) $(COMPOSE) $(OTP_FILES) --profile core --profile collection --profile full up -d --build --wait

down: ## Остановить
	$(COMPOSE) $(OTP_FILES) --profile core --profile collection --profile full down

prod: ## Деплой на сервер: собрать и поднять прод-стек за Caddy (нужен .env с DOMAIN)
	@test -f .env || (echo "Нет .env: cp .env.example .env и заполните DOMAIN/ACME_EMAIL"; exit 1)
	@docker info >/dev/null 2>&1 || { echo "docker не доступен"; exit 1; }
	COMPOSE="$(COMPOSE) $(PROD_FILES)" infra/postgres/refresh-db.sh  # новый дамп → данные, аудит сохраняется
	WEB_TARGET=built WEB_DIST=frontend/build/web $(COMPOSE) $(PROD_FILES) --profile core up -d --build --wait $(PROD_SERVICES)
	$(COMPOSE) $(PROD_FILES) exec -T caddy caddy reload --config /etc/caddy/Caddyfile  # новый Caddyfile без простоя
	COMPOSE="$(COMPOSE) $(PROD_FILES)" infra/warm.sh  # фото и тайлы в кэш шлюза до первого пользователя
	@echo "Прод поднят: https://$$(grep -m1 '^DOMAIN=' .env | cut -d= -f2)  (сертификат Let's Encrypt выпускается автоматически)"

warm: ## Прогреть кэш шлюза (фото отелей, тайлы региона) на локальном стеке
	infra/warm.sh

gh-graph: ## Упаковать граф GraphHopper в data/demo/graphhopper/graph-cache.tar.gz (после смены PBF или конфига)
	$(COMPOSE) exec -T graphhopper sh -c 'cd /gh && tar -czf - ./stamp ./graph-cache' > data/demo/graphhopper/graph-cache.tar.gz

prod-down: ## Остановить прод-стек (тома и БД сохраняются)
	$(COMPOSE) $(PROD_FILES) --profile core down

prod-logs: ## Логи прода (caddy + web + api)
	$(COMPOSE) $(PROD_FILES) logs -f --tail=100 caddy web api

clean: ## Остановить и удалить тома
	$(COMPOSE) $(OTP_FILES) --profile core --profile collection --profile full down -v

logs:
	$(COMPOSE) logs -f --tail=100

dev-db: ## Postgres/PostGIS (55432) и Redis (56379) для тестов
	@docker start odin-dev-db >/dev/null 2>&1 || docker run -d --name odin-dev-db -e POSTGRES_USER=odin \
	  -e POSTGRES_PASSWORD=odin -e POSTGRES_DB=odin -p 127.0.0.1:55432:5432 imresamu/postgis:16-3.4 >/dev/null
	@docker start odin-dev-redis >/dev/null 2>&1 || docker run -d --name odin-dev-redis -p 127.0.0.1:56379:6379 redis:7-alpine >/dev/null
	@# свежий контейнер ещё в initdb; по TCP (-h): временный сервер initdb слушает только сокет
	@for i in $$(seq 60); do docker exec odin-dev-db pg_isready -q -h 127.0.0.1 -U odin && break; sleep 1; done
	@echo "dev-db: postgres localhost:55432, redis localhost:56379"

dev-db-down:
	-docker rm -f odin-dev-db odin-dev-redis

contracts: ## Перегенерировать производные контракты (schemas/*.json, FeatureSpec в openapi)
	$(PYTHON) scripts/gen_contracts.py

lint: ## Все линтеры: ruff, mypy, import-linter, лимиты строк, dart analyze
	python3 scripts/check_size.py
	$(PYTHON) scripts/gen_contracts.py --check
	@for m in $(PY_MODULES); do echo "== lint $$m"; $(MAKE) -C $$m lint || exit 1; done
	$(MAKE) -C frontend lint

test: test-unit test-int test-contract ## unit + integration + contract

test-unit:
	@for m in $(PY_MODULES); do echo "== unit $$m"; $(MAKE) -C $$m test-unit || exit 1; done
	$(MAKE) -C frontend test

test-int: dev-db
	@for m in $(PY_MODULES); do echo "== int $$m"; $(MAKE) -C $$m test-int || exit 1; done

test-contract:
	$(PYTHON) scripts/gen_contracts.py --check
	@for m in $(PY_MODULES); do echo "== contract $$m"; $(MAKE) -C $$m test-contract || exit 1; done

E2E := $(COMPOSE) --profile core --profile e2e
E2E_SERVICES := api-e2e worker-e2e mcp-tools-e2e

test-e2e: ## Сквозные тесты на отдельной копии БД (odin_e2e) и своих api/worker/mcp; продовый стек не трогают
	@test -f .env || cp .env.example .env
	$(E2E) up -d --wait $(E2E_SERVICES) graphhopper
	E2E_API=http://localhost:18000 uv run --directory tests/e2e pytest -q; s=$$?; $(MAKE) e2e-down; exit $$s

e2e-down: ## Убрать e2e-контейнеры и БД odin_e2e
	$(E2E) rm -sf $(E2E_SERVICES) migrate-e2e e2e-db redis-e2e
	$(COMPOSE) exec -T postgres dropdb -U odin --if-exists --force odin_e2e

test-mut: ## Mutation testing domain-пакетов backend и agents
	$(MAKE) -C backend test-mut
	$(MAKE) -C agents test-mut

eval: ## Метрики качества против data/labels -> data/labels/report.md
	$(MAKE) -C data_pipeline eval

data: ## Полный пайплайн данных из сети (долго; демо-данные уже в data/demo)
	$(MAKE) -C data_pipeline all

docs: ## Пересобрать документацию (docs/build); образ docs собирается сам в `make demo`
	$(MAKE) -C docs build
