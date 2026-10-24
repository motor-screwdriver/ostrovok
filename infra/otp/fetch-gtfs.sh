#!/bin/sh
# Открытые GTFS без ключа -> infra/.cache/gtfs: FGC и Rodalies (Renfe Cercanías, вырезка района Барселоны —
# линия R2 Nord идёт в аэропорт). Метро/автобусы TMB — только с ключом (api.tmb.cat), их нет.
set -eu
dir="$(dirname "$0")"
out="$dir/../.cache/gtfs"
mkdir -p "$out"
curl -fsSL https://www.fgc.cat/google/google_transit.zip -o "$out/fgc.zip"
curl -fsSL https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip -o "$out/renfe.zip"
python3 "$dir/clip_gtfs.py" "$out/renfe.zip" "$out/renfe_bcn.zip"
