"""E2E на изолированной копии стека (`make test-e2e`: профиль e2e, БД odin_e2e, API на :18000).

Продовый стек не трогают: сдвиг часов и остановка mcp-tools идут в e2e-сервисах."""

import os
import subprocess
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest

API = os.environ.get("E2E_API", "http://localhost:18000")
ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def api() -> Iterator[httpx.Client]:
    with httpx.Client(base_url=API, timeout=30) as client:
        try:
            client.get("/health").raise_for_status()
        except httpx.HTTPError as exc:
            pytest.exit(f"API недоступен на {API}: запускайте через `make test-e2e` ({exc})", returncode=2)
        yield client


def compose(*args: str) -> str:
    res = subprocess.run(["docker", "compose", "--profile", "core", "--profile", "e2e", *args], cwd=ROOT, capture_output=True, text=True, check=True)
    return res.stdout


def wait_for(fn: Callable[[], Any], timeout: float = 180, every: float = 2) -> Any:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = fn()
        if value:
            return value
        time.sleep(every)
    raise AssertionError(f"не дождались за {timeout} с")


def search(api: httpx.Client, query: str, **extra: Any) -> dict[str, Any]:
    resp = api.post("/api/v1/search", json={"query": query, **extra})
    assert resp.status_code == 200, resp.text
    return resp.json()  # type: ignore[no-any-return]
