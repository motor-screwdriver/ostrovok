"""Schemathesis по contracts/openapi.yaml против живого приложения (uvicorn в потоке, своя БД и Redis db 13).

Проверки по умолчанию: нет 5xx, статус описан в контракте, тело и заголовки соответствуют схеме,
негативные данные отклоняются. Ни одного 500 и ни одного ответа вне схемы.
"""

import asyncio
import os
import socket
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
import schemathesis
import uvicorn
import yaml
from fixtures import seed
from hypothesis import HealthCheck, settings
from odin_common.db.session import make_engine
from odin_common.db.testing import fresh_database
from odin_common.llm.fake import FakeLLM
from odin_common.settings import CommonSettings
from openapi_check import SPEC_PATH
from schemathesis.checks import positive_data_acceptance

from odin_api.bootstrap import build_container
from odin_api.interface.app import build_app

pytestmark = pytest.mark.contract


schema = schemathesis.openapi.from_dict(yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8")))


@pytest.fixture(scope="module")
def live_server(slice_catalog: Path) -> Iterator[str]:
    url = asyncio.run(fresh_database("odin_test_backend_contract"))

    async def prepare() -> None:
        engine = make_engine(url)
        await seed(engine, slice_catalog)
        await engine.dispose()

    asyncio.run(prepare())
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    settings_ = CommonSettings(database_url=url, redis_url="redis://localhost:56379/13", llm_mode="replay",
                               mcp_url="http://127.0.0.1:1", catalog_dir=slice_catalog.parent)  # fmt: skip
    app = build_app(build_container(settings_, llm=FakeLLM()), quality_metrics=False)
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started and time.time() < deadline:
        time.sleep(0.05)
    assert server.started, "uvicorn не стартовал"
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=10)


@schema.parametrize()
@settings(
    max_examples=int(os.environ.get("SCHEMATHESIS_EXAMPLES", "40")),
    deadline=None,
    suppress_health_check=list(HealthCheck),
    database=None,
)
def test_api_conforms_to_openapi_contract(case, live_server):
    # «2–3 РАЗНЫХ отеля» не выразить regex'ом: ids=A,A валиден по схеме, но backend честно отвечает 422
    # Semantic amenity moderation cannot be expressed by a JSON Schema regex.
    semantic_validation = {"GET /api/v1/compare", "POST /api/v1/catalog/features"}
    skip = [positive_data_acceptance] if case.operation.label in semantic_validation else None
    case.call_and_validate(base_url=live_server, excluded_checks=skip)
