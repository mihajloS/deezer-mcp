"""The MCP contract: which tools exist and what their inputs and outputs look like.

These pass already – they test the skeleton, not the Deezer calls.
"""

import pytest
from fastmcp.exceptions import ToolError

from deezer_mcp.server import deezer_token


async def tools_by_name(client):
    return {t.name: t for t in await client.list_tools()}


async def test_exposes_exactly_the_three_tools(client):
    assert set(await tools_by_name(client)) == {
        "search_track",
        "create_playlist",
        "add_tracks",
    }


async def test_every_tool_has_a_description(client):
    for tool in (await tools_by_name(client)).values():
        assert tool.description, f"{tool.name} needs a docstring"


async def test_search_track_input(client):
    schema = (await tools_by_name(client))["search_track"].input_schema
    assert schema["required"] == ["query"]
    assert schema["properties"]["query"]["type"] == "string"
    limit = schema["properties"]["limit"]
    assert (limit["type"], limit["default"]) == ("integer", 10)
    assert (limit["minimum"], limit["maximum"]) == (1, 50)


async def test_search_track_output_is_a_list_of_tracks(client):
    schema = (await tools_by_name(client))["search_track"].output_schema
    result = schema["properties"]["result"]
    assert result["type"] == "array"
    item = result["items"]
    if "$ref" in item:  # pydantic puts nested models under $defs
        item = schema["$defs"][item["$ref"].rsplit("/", 1)[-1]]
    assert set(item["properties"]) == {
        "id",
        "title",
        "artist",
        "album",
        "duration",
        "link",
    }


async def test_create_playlist_contract(client):
    tool = (await tools_by_name(client))["create_playlist"]
    assert tool.input_schema["required"] == ["title"]
    assert tool.output_schema["properties"]["result"]["type"] == "integer"


async def test_add_tracks_contract(client):
    tool = (await tools_by_name(client))["add_tracks"]
    props = tool.input_schema["properties"]
    assert sorted(tool.input_schema["required"]) == ["playlist_id", "track_ids"]
    assert props["playlist_id"]["type"] == "integer"
    assert props["track_ids"]["type"] == "array"
    assert props["track_ids"]["items"]["type"] == "integer"
    assert tool.output_schema["properties"]["result"]["type"] == "boolean"


async def test_add_tracks_rejects_an_empty_list_before_calling_deezer(
    client, deezer, token
):
    with pytest.raises(ToolError):
        await client.call_tool("add_tracks", {"playlist_id": 1, "track_ids": []})
    assert not deezer.calls


async def test_search_track_rejects_an_empty_query(client, deezer):
    with pytest.raises(ToolError):
        await client.call_tool("search_track", {"query": ""})
    assert not deezer.calls


def test_deezer_token_reads_the_environment(token):
    assert deezer_token() == "test-token"


def test_deezer_token_missing_is_a_clear_error():
    with pytest.raises(ToolError, match="DEEZER_TOKEN"):
        deezer_token()
