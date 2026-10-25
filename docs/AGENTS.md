# AGENTS.md — docs

Сайт документации «О!дин шаг»: Docusaurus 3, русский язык, без блога. Страницы лежат в `content/`, корень сайта это
страница «Что это и зачем».

## Команды

- `make gen` перегенерирует `content/_generated/` из данных репозитория (нужен `npm ci`, делается сам).
- `make build` (gen + `docusaurus build`) собирает сайт в `build/`. Ошибки в ссылках и якорях роняют сборку.
- `make start` запускает dev-сервер. `make diagrams` проверяет все `_diagrams/*.mmd` через mermaid-cli (нужен Chrome).
- После правок `docs/` — `make bundle` из корня и коммит `infra/bundles/docs.*` (сервис docs раздаёт готовую сборку).
- `docker build --target site -o docs/build docs` собирает сайт без node на хосте. Контекст сборки это `docs/`, поэтому `content/_generated/`
  должен лежать в репозитории актуальным: после правок каталога, контрактов или источников выполните `make -C docs gen`.

## Что генерируется

| Файл в `content/_generated/` | Источник |
|---|---|
| `features.md` | `catalog/features/*.yaml` |
| `trust.md` | `catalog/trust.yaml` |
| `sources.md` | `data_pipeline/sources/*.yaml` (пустой или отсутствующий каталог допустим) |
| `api.md` | `contracts/openapi.yaml` |
| `mcp-tools.md` | `contracts/mcp-tools.yaml` |
| `diagram-*.md` | `docs/_diagrams/*.mmd` |

Эти файлы руками не правим. Скрипт: `scripts/gen.mjs` (Node, `js-yaml`). Имена полей источников в нём допускают
несколько вариантов, потому что формат пишет модуль data.

## Правила

- Диаграммы правим в `_diagrams/*.mmd`, страницы только подключают их (`import X from '../_generated/diagram-….md'`).
  Диаграмма должна совпадать с реализацией: сервисы compose, инструменты из `contracts/mcp-tools.yaml`, таблицы из `odin_common/db`.
- Страницы с импортами это `.mdx`, остальные `.md`. Не добавляйте `"type": "module"` в `package.json`: Docusaurus тогда
  не бандлит страницы в серверную сборку. Конфиг и сайдбар названы `.mjs` по той же причине.
- Тексты по-русски, конкретные, с числами и примерами. Проверять скиллом humanizer. Без длинных тире и «воды».
- Числа в примерах достоверности пересчитывайте по формуле из `catalog/trust.yaml`, если меняются надёжности или TTL.
- Версии зависимостей закреплены точно, `package-lock.json` обязателен. `@mermaid-js/layout-elk` нужен теме mermaid.
