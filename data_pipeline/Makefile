# data_pipeline: download -> clip -> load -> dsm -> hgt -> media -> labels -> tiles; seed -> eval -> dump (python -m odin_data <этап>)
UV := uv run python -I -m odin_data
# Живой стек compose: Postgres на 55433, контейнер sys-i-sos-postgres-1, воркер агентов — сервис worker.
LIVE_DB ?= postgresql://odin:odin@localhost:55433/odin
LIVE_CONTAINER ?= sys-i-sos-postgres-1

.PHONY: lint test test-unit test-int test-contract test-mut all download clip load units dump eval seed demo-data trees hut

lint:
	uv run ruff check src tests
	uv run ruff format --check src tests
	uv run mypy src
	uv run lint-imports
	python3 ../scripts/check_size.py src tests

test: test-unit test-int

test-unit:
	uv run pytest -q tests/unit

test-int:
	uv run pytest -q tests/integration

test-contract: ## контрактов у пайплайна нет
	@echo "no contracts in data_pipeline"

test-mut: ## no-op: не domain backend/agents
	@echo "skip"

all: ## БД с нуля до разметки: download clip load dsm hgt media labels tiles (HOTEL_LIMIT=200 по умолчанию)
	$(UV) all

download: ## скачать источники в .cache
	$(UV) download

clip: ## обрезать PBF до Барселоны -> data/demo/osm
	$(UV) clip

trees: ## деревья OSM -> osm_features (аддитивно)
	$(UV) trees

hut: ## слой city:hut (туристические квартиры Open Data BCN)
	$(UV) hut

load: ## районы, отели, здания, юниты, шум, городские слои, Overture
	$(UV) load

units: ## пересчитать юниты
	$(UV) units

dump: ## pg_dump (без HTML сайтов отелей) -> data/demo/odin.dump; для живого стека: make dump DB_CONTAINER=$(LIVE_CONTAINER)
	$(UV) dump

eval: ## сравнить feature_values с data/labels/labels.csv
	$(UV) eval

seed: ## засев агентов (sync каталога + fan_out всех признаков) в работающем стеке; нужен до eval и dump
	cd .. && docker compose exec -T worker python -m odin_agents seed

# Полный воспроизводимый путь демо-среза (из сети, долго). Порядок важен: eval и dump нужны feature_values.
# 0) make -C .. dev-db   (Postgres :55432 с PostGIS; схема — alembic: docker compose up migrate или backend migrate)
# 1) make all            2) поднять стек (make -C .. demo) на этой же БД   3) make seed (ждать окончания очередей)
# 4) make eval           5) make dump DB_CONTAINER=<контейнер БД>
demo-data: ## подсказка по порядку шагов демо-среза
	@sed -n '/^# Полный воспроизводимый/,/^demo-data/p' Makefile | grep '^#'
