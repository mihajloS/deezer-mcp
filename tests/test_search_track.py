"""search_track: GET /search, public, no token."""

import pytest
from fastmcp.exceptions import ToolError

from tests.deezer_fakes import NO_DATA, SEARCH_RESPONSE, SEARCH_TRACKS, sent_params, todo


@todo
async def test_returns_tracks_flattened_from_deezer(client, deezer):
    deezer.get("/search").respond(json=SEARCH_RESPONSE)

    result = await client.call_tool("search_track", {"query": "daft punk", "limit": 2})

    assert result.structured_content == {"result": SEARCH_TRACKS}


@todo
async def test_sends_query_and_limit(client, deezer):
    route = deezer.get("/search").respond(json=SEARCH_RESPONSE)

    await client.call_tool("search_track", {"query": "daft punk", "limit": 2})

    params = sent_params(route.calls.last.request)
    assert params["q"] == "daft punk"
    assert params["limit"] == "2"


@todo
async def test_works_without_a_token_and_does_not_send_one(client, deezer):
    route = deezer.get("/search").respond(json=SEARCH_RESPONSE)

    await client.call_tool("search_track", {"query": "daft punk"})

    assert "access_token" not in sent_params(route.calls.last.request)


@todo
async def test_no_matches_is_an_empty_list(client, deezer):
    deezer.get("/search").respond(json={"data": [], "total": 0})

    result = await client.call_tool("search_track", {"query": "zzzzzz"})

    assert result.structured_content == {"result": []}


@todo
async def test_deezer_error_with_http_200_becomes_a_tool_error(client, deezer):
    deezer.get("/search").respond(json=NO_DATA)

    with pytest.raises(ToolError, match="no data"):
        await client.call_tool("search_track", {"query": "daft punk"})
