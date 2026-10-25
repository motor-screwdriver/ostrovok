#!/bin/bash
# Смоук-тест и прогрев: примеры-чипы фронта через POST /api/v1/search. Ненулевой код — стек не отвечает или выдача пуста.
# Заодно даёт трафик метрикам, чтобы дашборд «Поиск» в Grafana не был пустым.
API="${API:-http://localhost:8000}"
fail=0
while IFS= read -r q; do
  # ponytail: тело через stdin — git-bash на Windows коверкает кириллицу в аргументе -d
  n=$(printf '{"query":"%s","limit":5}' "$q" | curl -fsS -m 60 -XPOST "$API/api/v1/search" -H 'content-type: application/json' -d @- \
    | python3 -c 'import json,sys; print(len(json.load(sys.stdin)["results"]))') || n=ERR
  echo "  поиск "$q": $n отелей"
  [ "$n" != ERR ] && [ "$n" -gt 0 ] || fail=1
done <<'Q'
тихий номер с видом на закат недалеко от моря
с собакой до 10 кг, рядом парк
чтобы ночью работала аптека и был быстрый интернет
рядом зарядка для электромобиля
с видом на море, чтобы дойти до пляжа за 10 минут
Q
[ $fail = 0 ] || { echo "ОШИБКА: смоук-поиск не прошёл (docker compose logs api)" >&2; exit 1; }
