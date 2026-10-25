#!/bin/sh
# Готовые сборки в репозитории (Git LFS, infra/bundles/): чистый `make demo` не качает Flutter SDK и node_modules
# и не компилирует — распаковка за секунды. Сборка привязана к хэшу содержимого исходников: исходники изменились —
# бандл не подходит и собирается заново (устаревшая сборка не подсунется).
#
#   infra/bundle.sh hash   web|docs   хэш текущих исходников (рабочая копия, не HEAD: правки без коммита тоже считаются)
#   infra/bundle.sh fresh  web|docs   код 0, если сборка в OUT собрана из текущих исходников
#   infra/bundle.sh unpack web|docs   распаковать бандл в OUT, если он от текущих исходников (код 1 — не подходит)
#   infra/bundle.sh pack   web|docs   упаковать OUT в бандл (после сборки; коммитится вместе с исходниками)
set -eu
cd "$(dirname "$0")/.."
cmd=$1 name=$2
case $name in
  web) out=frontend/build/web
       src="frontend/lib frontend/web frontend/assets frontend/packages frontend/pubspec.yaml frontend/pubspec.lock" ;;
  docs) out=docs/build
        src="docs/content docs/src docs/static docs/_diagrams docs/docusaurus.config.mjs docs/sidebars.mjs docs/package.json docs/package-lock.json" ;;
  *) echo "bundle: неизвестный бандл $name" >&2; exit 2 ;;
esac
bundle=infra/bundles/$name.tar.gz
stamp=infra/bundles/$name.sha

# Пути и содержимое всех файлов исходников (кроме игнорируемых git: build/, node_modules/). Без git — пусто (не совпадёт).
hash() {
  # LC_ALL=C и quotepath=off: одинаковый порядок и имена на любой машине (иначе хэш у жюри не совпадёт)
  git -c core.quotepath=off ls-files -co --exclude-standard -- $src 2>/dev/null | LC_ALL=C sort | while read -r f; do [ -f "$f" ] && echo "$f"; done \
    > "${TMPDIR:-/tmp}/odin-bundle-$name" || true
  [ -s "${TMPDIR:-/tmp}/odin-bundle-$name" ] || { echo none; return; }
  git hash-object --stdin-paths < "${TMPDIR:-/tmp}/odin-bundle-$name" | paste -d' ' "${TMPDIR:-/tmp}/odin-bundle-$name" - \
    | git hash-object --stdin
}

case $cmd in
  hash) hash ;;
  fresh) [ "$(cat "$out/.src-hash" 2>/dev/null)" = "$(hash)" ] ;;
  unpack)
    h=$(hash)
    [ "$h" != none ] && [ "$(cat "$stamp" 2>/dev/null)" = "$h" ] || exit 1
    gzip -t "$bundle" 2>/dev/null || { echo "bundle: $bundle не архив (git lfs pull?)" >&2; exit 1; }
    rm -rf "$out" && mkdir -p "$out" && tar -xzf "$bundle" -C "$out"
    echo "$h" > "$out/.src-hash"
    echo "bundle: $name распакован из $bundle" ;;
  pack)
    [ -f "$out/index.html" ] || { echo "bundle: нет сборки $out" >&2; exit 1; }
    h=$(hash)
    [ "$(cat "$out/.src-hash" 2>/dev/null)" = "$h" ] || { echo "bundle: $out собран не из текущих исходников" >&2; exit 1; }
    # tar.gz не детерминирован: тот же бандл заново не пакуем (иначе лишний объект в LFS)
    [ -f "$bundle" ] && [ "$(cat "$stamp" 2>/dev/null)" = "$h" ] && { echo "bundle: $name актуален"; exit 0; }
    mkdir -p infra/bundles
    # *.symbols — отладочные символы CanvasKit, в браузер не грузятся
    # macOS bsdtar без xattr/AppleDouble: GNU tar у жюри не должен ругаться на заголовки
    mac=$(tar --version | grep -q bsdtar && echo "--no-mac-metadata --no-xattrs" || true)
    COPYFILE_DISABLE=1 tar $mac -czf "$bundle" -C "$out" --exclude='*.symbols' --exclude=.src-hash .
    echo "$h" > "$stamp" && echo "$h" > "$out/.src-hash"
    echo "bundle: $bundle ($(du -h "$bundle" | cut -f1)), исходники $h" ;;
  *) echo "bundle: неизвестная команда $cmd" >&2; exit 2 ;;
esac
