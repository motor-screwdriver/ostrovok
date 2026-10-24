"""Считает долю убитых мутантов из mutants/**/*.meta (exit_code 0 = выжил) и падает, если она ниже цели."""

import glob
import json
import sys
from pathlib import Path

TARGET = 0.70


def main() -> int:
    codes = [
        c
        for f in glob.glob("mutants/**/*.meta", recursive=True)
        for c in json.loads(Path(f).read_text())["exit_code_by_key"].values()
    ]
    codes = [c for c in codes if c is not None]
    killed = sum(1 for c in codes if c != 0)
    score = killed / len(codes) if codes else 0.0
    print(f"mutation score: {killed}/{len(codes)} = {score:.1%} (цель {TARGET:.0%})")
    return 0 if score >= TARGET else 1


if __name__ == "__main__":
    sys.exit(main())
