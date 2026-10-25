"""One controlled Gemini structured-output request: four FeatureSpec types, no jobs or MCP.

uv run --directory agents python ../scripts/smoke_feature_author.py --env-file ../.env \
  --database-url postgresql+asyncpg://odin:odin@localhost:55433/odin
"""

import argparse
import asyncio
import json
import os
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import cast

from odin_common.catalog import FeatureSpec
from odin_common.llm import GeminiLLM, LLMUnavailable
from odin_common.llm.diagnostics import validation_diagnostic
from odin_common.llm.gemini_options import GEMINI_MODEL, gemini_options
from pydantic import BaseModel, ConfigDict
from smoke_gemini import load_env

from odin_agents.application.context import Ctx, Limits
from odin_agents.application.feature_author import author_request, parse_spec
from odin_agents.infrastructure.files import load_tools

ROOT = Path(__file__).resolve().parents[1]


class FeatureBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    boolean: FeatureSpec
    numeric: FeatureSpec
    enum: FeatureSpec
    text: FeatureSpec


async def smoke(dsn: str) -> bool:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        print(json.dumps({"ok": False, "skipped": "GEMINI_API_KEY отсутствует"}, ensure_ascii=False))
        return False
    ctx = cast(Ctx, SimpleNamespace(tools=load_tools(ROOT / "contracts"), limits=Limits()))
    tasks = (
        "Верни четыре независимых FeatureSpec под ключами boolean, numeric, enum, text. "
        "boolean: Есть ли парковка в отеле? (boolean); numeric: Сколько минут пешком до метро? (number). "
        "enum: Тип парковки: открытая/крытая/подземная (enum). "
        "text: Описание условий хранения багажа (string). Не извлекай факты и не вызывай инструменты."
    )
    req = replace(author_request(ctx, tasks), schema=FeatureBatch.model_json_schema(), max_tokens=6500)
    llm = GeminiLLM(
        key, {"fast": GEMINI_MODEL, "smart": GEMINI_MODEL}, options=replace(gemini_options(dsn), max_output_tokens=6500)
    )
    try:
        response = await llm.complete_json(req)  # GeminiOptions permits exactly one HTTP attempt.
        batch = FeatureBatch.model_validate(response.data)
        parsed = {
            name: parse_spec(getattr(batch, name).model_dump(mode="json"), ctx) for name in FeatureBatch.model_fields
        }
        assert [s.value_schema.type for s in parsed.values()] == ["boolean", "number", "enum", "string"]
    except (LLMUnavailable, ValueError, AssertionError) as exc:
        print(json.dumps({"ok": False, **validation_diagnostic(exc)}, ensure_ascii=False))
        return False
    return _report(response, parsed)


def _report(response, parsed) -> bool:
    print(
        json.dumps(
            {
                "ok": True,
                "provider": "gemini",
                "http_attempts_max": 1,
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "features": [
                    {"code": s.code, "type": s.value_schema.type, "paths": [h.value_path for h in s.tool_hints]}
                    for s in parsed.values()
                ],
            },
            ensure_ascii=False,
        )
    )
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-file", type=Path, required=True)
    parser.add_argument("--database-url", required=True)
    args = parser.parse_args()
    load_env(args.env_file)
    raise SystemExit(0 if asyncio.run(smoke(args.database_url)) else 1)
