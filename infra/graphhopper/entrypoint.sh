#!/bin/sh
# Первый старт: импорт PBF + высоты Copernicus (skadi) в /gh/graph-cache (том gh-data), потом сервер.
# Следующие старты грузят готовый граф за секунды. Сменился PBF — граф пересобирается.
set -eu
PBF="${GH_PBF:-/osm/barcelona.osm.pbf}"
[ -f "$PBF" ] || { echo "graphhopper: нет $PBF (data/demo/osm/barcelona.osm.pbf)" >&2; exit 1; }

mkdir -p /gh/skadi
cp -n /skadi/*.hgt.gz /gh/skadi/ 2>/dev/null || true   # офлайн-высоты из data/demo/graphhopper/skadi

stamp="$(stat -c '%s %Y' "$PBF") $(md5sum /config/config.yml | cut -d' ' -f1)"
if [ "$(cat /gh/stamp 2>/dev/null)" != "$stamp" ] || [ ! -f /gh/graph-cache/properties ]; then
  echo "graphhopper: нет графа, новый PBF или конфиг — импорт (1-3 мин)"
  rm -rf /gh/graph-cache
  echo "$stamp" > /gh/stamp
fi

cd /graphhopper
exec java ${JAVA_OPTS:--Xmx1500m -Xms512m} -Ddw.graphhopper.datareader.file="$PBF" \
  -jar graphhopper-web-*.jar server /config/config.yml
