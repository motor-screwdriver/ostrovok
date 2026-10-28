#!/bin/sh
# Открытые GTFS без ключа -> infra/.cache/gtfs: FGC и Rodalies (Renfe Cercanías, вырезка района Барселоны —
# линия R2 Nord идёт в аэропорт). Метро/автобусы/фуникулёр TMB (L9 Sud до терминалов) — с ключом developer.tmb.cat:
# TMB_APP_ID/TMB_APP_KEY из окружения или .env; без ключа шаг пропускается, OTP строится без TMB.
set -eu
dir="$(dirname "$0")"
out="$dir/../.cache/gtfs"
mkdir -p "$out"
curl -fsSL --retry 3 --retry-all-errors https://www.fgc.cat/google/google_transit.zip -o "$out/fgc.zip"
curl -fsSL --retry 3 --retry-all-errors -C - https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip -o "$out/renfe.zip"
python3 "$dir/clip_gtfs.py" "$out/renfe.zip" "$out/renfe_bcn.zip"

env_file="$dir/../../.env"
from_env() { [ -f "$env_file" ] && sed -n "s/^$1=\([^[:space:]#]*\).*/\1/p" "$env_file" | head -1; }
app_id="${TMB_APP_ID:-$(from_env TMB_APP_ID)}"
app_key="${TMB_APP_KEY:-$(from_env TMB_APP_KEY)}"
if [ -n "$app_id" ] && [ -n "$app_key" ]; then
  # ключ в URL не печатаем: curl -s, ошибка — без адреса
  curl -fsS "https://api.tmb.cat/v1/static/datasets/gtfs.zip?app_id=$app_id&app_key=$app_key" -o "$out/tmb.zip.part" \
    || { echo "gtfs: TMB не скачался (проверьте TMB_APP_ID/TMB_APP_KEY)" >&2; rm -f "$out/tmb.zip.part"; exit 1; }
  mv "$out/tmb.zip.part" "$out/tmb.zip"
  echo "gtfs: TMB скачан -> $out/tmb.zip (make demo-full подключит его к OTP)"
else
  echo "gtfs: TMB пропущен — нет TMB_APP_ID/TMB_APP_KEY (developer.tmb.cat)"
fi
