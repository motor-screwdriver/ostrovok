"""Один маленький реальный Gemini-запрос со строгой схемой. Не запускает worker/MCP/сбор.

uv run --directory agents python ../scripts/smoke_gemini.py --env-file ../.env --database-url postgresql+asyncpg://odin:odin@localhost:55433/odin
"""

import argparse
import asyncio
import json
import os
import shlex
from pathlib import Path
from typing import Literal

from odin_common.llm import GeminiLLM, LLMRequest, LLMUnavailable
from odin_common.llm.gemini_options import GEMINI_MODEL, gemini_options
from pydantic import BaseModel, ConfigDict


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["finish"]
    step: None
    observe: Literal[False]
    reason: str


def load_env(path: Path) -> None:
    # Не source/eval: значения ключей не выполняются и не выводятся, существующий env имеет приоритет.
    for line in path.read_text().splitlines():
        clean = line.strip().removeprefix("export ")
        if clean.startswith("#") or "=" not in clean:
            continue
        name, value = clean.split("=", 1)
        values = shlex.split(value, comments=True)
        os.environ.setdefault(name.strip(), values[0] if values else "")


async def smoke(dsn: str) -> None:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY отсутствует; добавьте ключ локально в env-файл")
    options = gemini_options(dsn)
    llm = GeminiLLM(key, {"fast": GEMINI_MODEL, "smart": GEMINI_MODEL}, options=options)
    req = LLMRequest(
        "gemini_smoke",
        "fast",
        "Проверка JSON-решения агента. Заверши, не вызывай инструменты.",
        "Верни action=finish, step=null, observe=false, reason=smoke_ok.",
        Decision.model_json_schema(),
        max_tokens=512,
    )
    try:
        result = await llm.complete_json(req)
        parsed = Decision.model_validate(result.data)
    except LLMUnavailable as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        raise SystemExit(1) from None
    print(
        json.dumps(
            {
                "ok": True,
                "provider": result.meta["provider"],
                "model": result.model,
                "decision": parsed.model_dump(),
                "input_tokens": result.input_tokens,
                "output_tokens": result.output_tokens,
                "max_http_attempts": 1,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-file", type=Path, required=True)
    parser.add_argument("--database-url", required=True)
    args = parser.parse_args()
    load_env(args.env_file)
    asyncio.run(smoke(args.database_url))
