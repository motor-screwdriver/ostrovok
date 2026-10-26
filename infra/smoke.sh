#!/bin/bash
# Смоук-поиск: HTTP/структура, частичные совпадения и жёсткие фильтры и отдельная группа unknown; ноль совпадений допустим.
# Контрольный поиск без условий проверяет, что демоданные доступны, без collect/fan-out.
script="$(dirname "$0")/../scripts/smoke_search.py"
# Python на хосте не обязателен (README): на Windows python3 бывает заглушкой Microsoft Store, которая ничего не запускает.
# Тогда тот же скрипт (только stdlib) идёт в контейнере api — API в нём на localhost:8000.
if python3 -c 'import sys' >/dev/null 2>&1; then
  exec python3 "$script"
fi
exec ${COMPOSE:-docker compose} exec -T -e API=http://localhost:8000 api python - < "$script"
