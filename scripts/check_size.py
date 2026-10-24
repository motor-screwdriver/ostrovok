"""Лимиты размера: файл <= 250 строк, функция/метод <= 40 строк (Python и Dart).

Исключения — сгенерированный код и миграции (EXCLUDE). Запуск: python scripts/check_size.py [пути...]
"""

import ast
import re
import sys
from pathlib import Path

MAX_FILE, MAX_FUNC = 250, 40
ROOT = Path(__file__).resolve().parents[1]
EXCLUDE = (
    "/.venv/", "/node_modules/", "/build/", "/.dart_tool/", "/migrations/", "/generated/",
    "/packages/api_client/", ".g.dart", ".freezed.dart", "/data/", "/docs/build/", "/.docusaurus/",
    "/mutants/", "/.mypy_cache/", "/.ruff_cache/", "/ios/", "/android/", "/macos/", "/linux/", "/windows/",
)
DART_FUNC = re.compile(r"^\s*(?:[\w<>?,\[\] ]+\s+)?[\w$]+\s*(?:<[^>]*>)?\s*\([^;]*\)\s*(?:async\*?|sync\*)?\s*\{\s*$")


def python_violations(path: Path, lines: list[str]) -> list[str]:
    try:
        tree = ast.parse("\n".join(lines))
    except SyntaxError as exc:
        return [f"{path}: синтаксическая ошибка {exc}"]
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            start = node.decorator_list[0].lineno if node.decorator_list else node.lineno
            size = (node.end_lineno or node.lineno) - start + 1
            if size > MAX_FUNC:
                out.append(f"{path}:{node.lineno}: функция {node.name} — {size} строк (> {MAX_FUNC})")
    return out


def dart_violations(path: Path, lines: list[str]) -> list[str]:
    """Грубый счёт по фигурным скобкам: от сигнатуры до закрывающей скобки того же уровня."""
    out = []
    for i, line in enumerate(lines):
        if not DART_FUNC.match(line) or re.match(r"^\s*(if|for|while|switch|catch|class)\b", line):
            continue
        depth, j = 0, i
        for j in range(i, len(lines)):
            depth += lines[j].count("{") - lines[j].count("}")
            if depth <= 0:
                break
        if j - i + 1 > MAX_FUNC:
            out.append(f"{path}:{i + 1}: функция — {j - i + 1} строк (> {MAX_FUNC})")
    return out


def check(path: Path) -> list[str]:
    posix = path.resolve().as_posix()
    if any(x in posix for x in EXCLUDE):
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    out = [f"{path}: файл {len(lines)} строк (> {MAX_FILE})"] if len(lines) > MAX_FILE else []
    return out + (python_violations(path, lines) if path.suffix == ".py" else dart_violations(path, lines))


def main(args: list[str]) -> int:
    roots = [Path(a) for a in args] or [ROOT]
    files = [f for r in roots for f in ([r] if r.is_file() else [*r.rglob("*.py"), *r.rglob("*.dart")])]
    problems = [p for f in sorted(set(files)) for p in check(f)]
    print("\n".join(problems) or f"check_size: ok ({len(files)} файлов)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
