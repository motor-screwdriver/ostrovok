"""Контракты: каталог валиден против FeatureSpec.json; производные схемы не разошлись с моделью."""

import copy
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
SCHEMA = yaml.safe_load((ROOT / "contracts/schemas/FeatureSpec.json").read_text(encoding="utf-8"))
SPECS = sorted((ROOT / "catalog/features").glob("*.yaml"))

pytestmark = pytest.mark.contract


@pytest.mark.parametrize("path", SPECS, ids=lambda p: p.name)
def test_catalog_yaml_when_loaded_then_valid_against_schema(path: Path) -> None:
    jsonschema.validate(yaml.safe_load(path.read_text(encoding="utf-8")), SCHEMA)


@pytest.mark.parametrize("field", SCHEMA["required"])
def test_catalog_yaml_when_required_field_removed_then_invalid(field: str) -> None:
    spec = yaml.safe_load(SPECS[0].read_text(encoding="utf-8"))
    broken = copy.deepcopy(spec)
    broken.pop(field)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(broken, SCHEMA)


def test_generated_contracts_when_checked_then_in_sync_with_pydantic() -> None:
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts/gen_contracts.py"), "--check"], check=False, capture_output=True, text=True
    )
    assert res.returncode == 0, res.stdout


def test_mcp_tool_hints_when_catalog_loaded_then_tools_exist() -> None:
    tools = yaml.safe_load((ROOT / "contracts/mcp-tools.yaml").read_text(encoding="utf-8"))["servers"]
    known = {f"{srv}.{name}" for srv, body in tools.items() for name in body["tools"]}
    used = {h["tool"] for p in SPECS for h in (yaml.safe_load(p.read_text(encoding="utf-8")).get("tool_hints") or [])}
    assert used <= known, used - known
