#!/bin/bash
# Первый старт пустого тома: восстановить демо-дамп data/demo/odin.dump (pg_dump -Fc) в БД odin.
# Нет дампа — пропускаем: схему создаст сервис migrate, данные — data-пайплайн.
# БД пересоздаётся пустой (без расширений, созданных при инициализации образа), чтобы CREATE EXTENSION/схемы
# из дампа не конфликтовали с уже созданными.
set -euo pipefail
DUMP=/demo/odin.dump
DB="${POSTGRES_DB:-odin}"

if [ ! -s "$DUMP" ]; then
  echo "restore-demo: $DUMP нет — пропускаю восстановление"
  exit 0
fi

# Дамп из Git LFS без `git lfs pull` — текстовый указатель: падаем громко, иначе migrate создаст пустую схему.
if [ "$(head -c5 "$DUMP")" != "PGDMP" ]; then
  echo "restore-demo: ОШИБКА: $DUMP не дамп pg_dump (указатель Git LFS?). Выполните на хосте: git lfs install && git lfs pull" >&2
  exit 1
fi

echo "restore-demo: восстанавливаю $DUMP в $DB"
dropdb -U "$POSTGRES_USER" --if-exists --force "$DB"
createdb -U "$POSTGRES_USER" -O "$POSTGRES_USER" "$DB"
# Ошибки не фатальны (pg_restore возвращает 1 даже на «already exists»); проверяем результат ниже.
pg_restore -U "$POSTGRES_USER" -d "$DB" --no-owner --no-privileges -j 4 "$DUMP" \
  || echo "restore-demo: pg_restore завершился с предупреждениями (см. выше)"

psql -U "$POSTGRES_USER" -d "$DB" -v ON_ERROR_STOP=1 -c "CREATE EXTENSION IF NOT EXISTS postgis"
version=$(psql -U "$POSTGRES_USER" -d "$DB" -tAc "SELECT version_num FROM alembic_version" 2>/dev/null || true)
sha256sum "$DUMP" | cut -d' ' -f1 > "$PGDATA/demo-dump.sha"  # refresh-db.sh: этот дамп уже залит
echo "restore-demo: готово, alembic_version=${version:-нет} (migrate догонит до head)"
