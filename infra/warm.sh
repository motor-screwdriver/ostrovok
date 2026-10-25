#!/bin/sh
# Прогрев кэша шлюза после деплоя: первый пользователь не ждёт Wikimedia (0,5–1 с на фото) и рендер тайла (~0,3 с).
# Фото отелей (330 и 960 px, как просит приложение) и подложка региона @2x z11–15. Повторный запуск — почти мгновенно (HIT).
# Запросы идут изнутри контейнера web: порт шлюза наружу открывать не нужно.
# Использование: COMPOSE="docker compose -f docker-compose.yml -f docker-compose.prod.yml" infra/warm.sh
set -eu
C=${COMPOSE:-docker compose}
# Границы PMTiles региона (Барселона, /basemap/data.json).
W=2.03 S=41.30 E=2.25 N=41.49

{
  $C exec -T postgres psql -U odin -d odin -Atc "select thumb_url from hotel_media where thumb_url is not null" |
    sed -n 's#^https://thumb\.wikimedia\.org/#/media/thumb/#p' |
    sed 'p; s#/330px-#/960px-#'
  awk -v w=$W -v s=$S -v e=$E -v n=$N 'function x(l, z) { return int((l + 180) / 360 * 2 ^ z) }
    function y(l, z,  r) { r = l * 3.14159265 / 180; return int((1 - log(sin(r) / cos(r) + 1 / cos(r)) / 3.14159265) / 2 * 2 ^ z) }
    BEGIN { for (z = 11; z <= 15; z++) for (i = x(w, z); i <= x(e, z); i++) for (j = y(n, z); j <= y(s, z); j++)
      printf "/basemap/styles/light/%d/%d/%d@2x.webp\n", z, i, j }'
} | sort -u > /tmp/odin-warm.txt

echo "Прогрев: $(wc -l < /tmp/odin-warm.txt) адресов"
# ponytail: 4 потока — tileserver рендерит на CPU; больше потоков на слабом сервере только мешают живым запросам.
$C exec -T web sh -c 'xargs -P 4 -I{} wget -q -O /dev/null "http://127.0.0.1{}"' < /tmp/odin-warm.txt || true
rm -f /tmp/odin-warm.txt
echo "Прогрев готов"
