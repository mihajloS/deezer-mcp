import pytest
import respx
from fastmcp import Client

from deezer_mcp.server import DEEZER_API, mcp


@pytest.fixture(autouse=True)
def no_token(monkeypatch):
    """Start every test without DEEZER_TOKEN, so a real one never leaks in."""
    monkeypatch.delenv("DEEZER_TOKEN", raising=False)


@pytest.fixture
def token(monkeypatch) -> str:
    monkeypatch.setenv("DEEZER_TOKEN", "test-token")
    return "test-token"


@pytest.fixture
def deezer():
    """Fake api.deezer.com. Any request without a matching route fails the test,
    so the suite never reaches the real network."""
    with respx.mock(base_url=DEEZER_API, assert_all_called=False) as router:
        yield router


@pytest.fixture
async def client():
    """An MCP client talking to our server in memory – exactly what Claude sees."""
    async with Client(mcp) as c:
        yield c
