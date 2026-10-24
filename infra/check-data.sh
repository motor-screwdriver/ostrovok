#!/bin/bash
# Проверка перед `make demo`: файлы data/demo из Git LFS скачаны, а не остались указателями (~130 байт).
# Без `git lfs pull` дамп — текстовый указатель: restore молча пропускается, migrate создаёт пустую схему, стек пустой.
cd "$(dirname "$0")/.." || exit 1
bad=$(find data/demo -type f -size -1k -exec grep -l '^version https://git-lfs' {} + 2>/dev/null)
dump=data/demo/odin.dump
[ -f "$dump" ] && [ "$(head -c5 "$dump")" = "PGDMP" ] || bad="$bad $dump"
if [ -n "${bad// /}" ]; then
  echo "ОШИБКА: демо-данные не скачаны (файлы — указатели Git LFS или дамп повреждён):" >&2
  for f in $bad; do echo "  $f" >&2; done
  echo "Выполните: git lfs install && git lfs pull" >&2
  exit 1
fi
