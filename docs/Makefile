# Документация (Docusaurus). gen — страницы из данных репозитория, build — статический сайт в build/.
.PHONY: install gen build start diagrams clean

install:
	@test -d node_modules || npm ci

gen: install ## Перегенерировать content/_generated из catalog/, contracts/, data_pipeline/sources/
	node scripts/gen.mjs

build: gen ## Собрать сайт (build/)
	npm run build

start: gen ## Dev-сервер на :3000
	npm run start

diagrams: ## Проверить, что каждая диаграмма парсится mermaid-cli (нужен Chrome)
	node scripts/check-diagrams.mjs

clean:
	rm -rf build .docusaurus
