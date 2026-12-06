"""add_tracks: POST /playlist/{id}/tracks, needs DEEZER_TOKEN."""

import pytest
from fastmcp.exceptions import ToolError

from tests.deezer_fakes import INVALID_TOKEN, sent_params, todo

ARGS = {"playlist_id": 908622995, "track_ids": [136889400, 67238732]}


@todo
async def test_returns_true_when_deezer_confirms(client, deezer, token):
    deezer.post("/playlist/908622995/tracks").respond(json=True)

    result = await client.call_tool("add_tracks", ARGS)

    assert result.structured_content == {"result": True}


@todo
async def test_sends_comma_separated_songs_in_order_and_token(client, deezer, token):
    route = deezer.post("/playlist/908622995/tracks").respond(json=True)

    await client.call_tool("add_tracks", ARGS)

    params = sent_params(route.calls.last.request)
    assert params["songs"] == "136889400,67238732"
    assert params["access_token"] == token


@todo
async def test_missing_token_fails_before_calling_deezer(client, deezer):
    deezer.post("/playlist/908622995/tracks").respond(json=True)

    with pytest.raises(ToolError, match="DEEZER_TOKEN"):
        await client.call_tool("add_tracks", ARGS)
    assert not deezer.calls


@todo
async def test_deezer_error_with_http_200_becomes_a_tool_error(client, deezer, token):
    deezer.post("/playlist/908622995/tracks").respond(json=INVALID_TOKEN)

    with pytest.raises(ToolError, match="Invalid OAuth access token"):
        await client.call_tool("add_tracks", ARGS)
