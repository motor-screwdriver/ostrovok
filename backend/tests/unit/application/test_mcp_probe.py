import httpx
import pytest

from odin_api.infrastructure.mcp import HttpMcpProbe


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def probe(handler, clock=None):
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return HttpMcpProbe("http://mcp:8100/", clock or Clock(), client)


async def test_components_reads_per_server_statuses():
    p = probe(lambda r: httpx.Response(200, json={"servers": {"noise": "ok", "view": "down", "geo": {"status": "up"}}}))

    out = await p.components()

    assert [(c["name"], c["status"]) for c in out] == [("geo", "ok"), ("noise", "ok"), ("view", "down")]


async def test_components_plain_200_means_single_ok_server():
    out = await probe(lambda r: httpx.Response(200, json={"status": "ok"})).components()

    assert [(c["name"], c["status"], c["kind"]) for c in out] == [("mcp-tools", "ok", "mcp")]


@pytest.mark.parametrize(
    "handler", [lambda r: httpx.Response(503), lambda r: (_ for _ in ()).throw(httpx.ConnectError("x"))]
)
async def test_components_unavailable_server_is_down_not_exception(handler):
    out = await probe(handler).components()

    assert out[0]["status"] == "down"


async def test_components_result_is_cached_for_ten_seconds():
    calls, clock = [], Clock()

    def handler(request):
        calls.append(1)
        return httpx.Response(200, json={})

    p = probe(handler, clock)
    await p.components()
    clock.t += 9.9
    await p.components()
    clock.t += 0.2
    await p.components()

    assert len(calls) == 2
