#!/bin/sh
# Граф в /gh/graph-cache (том gh-data). Первый старт: готовый граф из data/demo/graphhopper/graph-cache.tar.gz (секунды),
# если он от того же PBF, конфига и версии GraphHopper; иначе импорт PBF + высоты Copernicus (1–3 мин, ~1,5 ГБ RAM).
# Следующие старты грузят граф за секунды. Обновить готовый граф: make gh-graph.
set -eu
PBF="${GH_PBF:-/osm/barcelona.osm.pbf}"
[ -f "$PBF" ] || { echo "graphhopper: нет $PBF (data/demo/osm/barcelona.osm.pbf)" >&2; exit 1; }

mkdir -p /gh/skadi
cp -n /prebuilt/skadi/*.hgt.gz /gh/skadi/ 2>/dev/null || true   # офлайн-высоты из data/demo/graphhopper/skadi

# Отпечаток по содержимому (не по mtime: у свежего клона даты файлов свои)
stamp="$(md5sum < "$PBF" | cut -d' ' -f1) $(md5sum < /config/config.yml | cut -d' ' -f1) $(basename /graphhopper/graphhopper-web-*.jar)"
if [ "$(cat /gh/stamp 2>/dev/null)" != "$stamp" ] || [ ! -f /gh/graph-cache/properties ]; then
  rm -rf /gh/graph-cache
  pre=/prebuilt/graph-cache.tar.gz
  if [ -f "$pre" ] && [ "$(tar -xzOf "$pre" ./stamp 2>/dev/null)" = "$stamp" ]; then
    tar -xzf "$pre" -C /gh && echo "graphhopper: готовый граф из data/demo"
  else
    echo "graphhopper: нет готового графа под этот PBF/конфиг — импорт (1-3 мин)"
  fi
  echo "$stamp" > /gh/stamp
fi

cd /graphhopper
exec java ${JAVA_OPTS:--Xmx1500m -Xms512m} -Ddw.graphhopper.datareader.file="$PBF" \
  -jar graphhopper-web-*.jar server /config/config.yml
