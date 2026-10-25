#!/bin/sh
# gzip_static: рядом с каждым текстовым/wasm-файлом статики кладём .gz (-9), nginx отдаёт его без сжатия на лету.
find "${1:-/usr/share/nginx/html}" -type f \( -name '*.js' -o -name '*.mjs' -o -name '*.wasm' -o -name '*.json' \
  -o -name '*.css' -o -name '*.html' -o -name '*.ttf' -o -name '*.otf' -o -name '*.symbols' \) -exec gzip -9 -k -f {} +
