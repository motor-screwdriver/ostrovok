#!/bin/bash
# Том БД переживает перезапуск и деплой, а демо-дамп в репозитории обновляется (фото, признаки, проверки качества).
# Сменился data/demo/odin.dump — перезаливаем данные из него, сохраняя накопленное: аудит LLM и API,
# геолокации IP, логи поиска и вопросов к отелям. Дамп тот же — ничего не делаем. Вызывается из `make demo` и `make prod`.
# sha залитого дампа лежит в самом томе (пишет initdb/20-restore-demo.sh): новый том не перезаливается второй раз,
# старый том после `git pull` — перезаливается.
# ponytail: ответы отельеров, данные на проде после прошлой заливки, теряются; нужны — добавить их таблицы в KEEP.
set -euo pipefail
: "${COMPOSE:?COMPOSE не задан (docker compose -f ... -f ...)}"
DUMP=/demo/odin.dump
STAMP=/var/lib/postgresql/data/demo-dump.sha
KEEP=(llm_audit request_audit client_geo search_log hotel_ask_log)

db() { $COMPOSE exec -T postgres "$@"; }
$COMPOSE --profile core up -d --wait postgres
sha=$(db sha256sum "$DUMP" | cut -d' ' -f1)
if [ "$(db cat "$STAMP" 2>/dev/null)" = "$sha" ]; then
  echo "refresh-db: дамп не менялся"
  exit 0
fi
$COMPOSE stop api worker mcp-tools || true   # пишущие в БД сервисы; `make prod` поднимет их заново
keep_args=$(printf -- '-t %s ' "${KEEP[@]}")
db sh -c "pg_dump -U odin -Fc --data-only $keep_args odin > /tmp/keep.dump"
db bash /docker-entrypoint-initdb.d/20-restore-demo.sh
$COMPOSE --profile core run --rm --build migrate   # схема KEEP-таблиц — до head, как была на проде
db psql -U odin -d odin -v ON_ERROR_STOP=1 -c "TRUNCATE $(IFS=,; echo "${KEEP[*]}")"
db pg_restore -U odin -d odin --data-only --disable-triggers /tmp/keep.dump
echo "refresh-db: данные из нового дампа, сохранены: ${KEEP[*]}"
