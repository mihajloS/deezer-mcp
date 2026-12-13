"""How the server runs: read-only mode and the HTTP health check.

These pass already – they test the skeleton, not the Deezer calls.
"""

import httpx
import pytest
from fastmcp import Client

from deezer_mcp import server
from deezer_mcp.server import WRITE, mcp, read_only


@pytest.mark.parametrize("value", ["1", "true", "TRUE", " yes "])
def test_read_only_on(monkeypatch, value):
    monkeypatch.setenv("DEEZER_MCP_READ_ONLY", value)
    assert read_only()


@pytest.mark.parametrize("value", [None, "", "0", "false", "no"])
def test_read_only_off(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("DEEZER_MCP_READ_ONLY", raising=False)
    else:
        monkeypatch.setenv("DEEZER_MCP_READ_ONLY", value)
    assert not read_only()


@pytest.fixture
def started(monkeypatch):
    """Call main() without starting a transport; undo what it changed on mcp."""
    monkeypatch.setattr(mcp, "run", lambda *args, **kwargs: None)
    yield server.main
    mcp.enable(tags={WRITE})


async def tool_names():
    async with Client(mcp) as c:
        return {t.name for t in await c.list_tools()}


async def test_read_only_offers_only_search_track(monkeypatch, started):
    monkeypatch.setenv("DEEZER_MCP_READ_ONLY", "1")
    started()
    assert await tool_names() == {"search_track"}


async def test_default_offers_all_three_tools(monkeypatch, started):
    monkeypatch.delenv("DEEZER_MCP_READ_ONLY", raising=False)
    started()
    assert await tool_names() == {"search_track", "create_playlist", "add_tracks"}


async def test_health_over_http():
    transport = httpx.ASGITransport(app=mcp.http_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http:
        response = await http.get("/health")
    assert (response.status_code, response.text) == (200, "ok")
