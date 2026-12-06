"""create_playlist: POST /user/me/playlists, needs DEEZER_TOKEN."""

import pytest
from fastmcp.exceptions import ToolError

from tests.deezer_fakes import INVALID_TOKEN, sent_params, todo


@todo
async def test_returns_the_new_playlist_id(client, deezer, token):
    deezer.post("/user/me/playlists").respond(json={"id": 908622995})

    result = await client.call_tool("create_playlist", {"title": "Road trip"})

    assert result.structured_content == {"result": 908622995}


@todo
async def test_sends_title_and_token(client, deezer, token):
    route = deezer.post("/user/me/playlists").respond(json={"id": 1})

    await client.call_tool("create_playlist", {"title": "Road trip"})

    params = sent_params(route.calls.last.request)
    assert params["title"] == "Road trip"
    assert params["access_token"] == token


@todo
async def test_missing_token_fails_before_calling_deezer(client, deezer):
    deezer.post("/user/me/playlists").respond(json={"id": 1})

    with pytest.raises(ToolError, match="DEEZER_TOKEN"):
        await client.call_tool("create_playlist", {"title": "Road trip"})
    assert not deezer.calls


@todo
async def test_invalid_token_becomes_a_tool_error(client, deezer, token):
    deezer.post("/user/me/playlists").respond(json=INVALID_TOKEN)

    with pytest.raises(ToolError, match="Invalid OAuth access token"):
        await client.call_tool("create_playlist", {"title": "Road trip"})
