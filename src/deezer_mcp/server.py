"""Deezer MCP server.

Data flow:

    Claude ──MCP (stdio)──► tool function below ──httpx──► https://api.deezer.com
                                    ▲                              │
                                    └──── JSON (errors too!) ◄─────┘

FastMCP turns each ``@mcp.tool`` function into an MCP tool: the signature
becomes the input schema, the return type the output schema and the docstring
the description the model reads.
"""

import os
from typing import Annotated

import httpx  # noqa: F401 – used by the tool bodies (tests mock httpx via respx)
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import BaseModel, Field

DEEZER_API = "https://api.deezer.com"

mcp = FastMCP(
    "deezer",
    instructions=(
        "Search Deezer tracks and build playlists. Use search_track to find "
        "track IDs, create_playlist to get a playlist ID, then add_tracks."
    ),
)


class Track(BaseModel):
    """A Deezer track, flattened from the /search response."""

    id: int = Field(description="Deezer track ID (use it in add_tracks)")
    title: str
    artist: str = Field(description="artist.name in the Deezer response")
    album: str = Field(description="album.title in the Deezer response")
    duration: int = Field(description="Length in seconds")
    link: str = Field(description="https://www.deezer.com/track/<id>")


def deezer_token() -> str:
    """Return DEEZER_TOKEN from the environment, or fail with a clear message."""
    token = os.environ.get("DEEZER_TOKEN", "").strip()
    if not token:
        raise ToolError(
            "DEEZER_TOKEN is not set. Write tools need an OAuth access token "
            "with manage_library permission (see README)."
        )
    return token


@mcp.tool
async def search_track(
    query: Annotated[
        str,
        Field(
            min_length=1,
            description='Free text, e.g. "daft punk one more time", or Deezer '
            'advanced search, e.g. artist:"daft punk" track:"one more time"',
        ),
    ],
    limit: Annotated[
        int, Field(ge=1, le=50, description="Max number of tracks to return")
    ] = 10,
) -> list[Track]:
    """Search Deezer for tracks. Public endpoint, no login needed.

    Returns the best matches first; an empty list means nothing was found.
    """
    # TODO(ti): GET {DEEZER_API}/search  sa q=query, limit=limit
    #   - bez access_token (javni endpoint)
    #   - Deezer greške stižu kao HTTP 200 + {"error": {"type", "message", "code"}}
    #     → raise ToolError sa tom porukom
    #   - svaki element iz "data" → Track (artist.name, album.title)
    raise NotImplementedError("TODO: search_track")


@mcp.tool
async def create_playlist(
    title: Annotated[str, Field(min_length=1, description="Playlist title")],
) -> int:
    """Create an empty playlist in the logged-in user's Deezer library.

    Returns the new playlist ID (pass it to add_tracks). Needs DEEZER_TOKEN.
    """
    # TODO(ti): POST {DEEZER_API}/user/me/playlists  sa title + access_token
    #   - token: deezer_token() – pre bilo kakvog HTTP poziva
    #   - parametri mogu u query string ili u form telo (oba rade);
    #     POST bez ikakvog tela Deezer odbija sa 411
    #   - odgovor {"id": 123} → vrati 123; {"error": …} → ToolError
    raise NotImplementedError("TODO: create_playlist")


@mcp.tool
async def add_tracks(
    playlist_id: Annotated[int, Field(description="ID from create_playlist")],
    track_ids: Annotated[
        list[int],
        Field(min_length=1, description="Deezer track IDs from search_track"),
    ],
) -> bool:
    """Append tracks to one of the user's playlists, in the given order.

    Returns True when Deezer confirms. Needs DEEZER_TOKEN.
    """
    # TODO(ti): POST {DEEZER_API}/playlist/{playlist_id}/tracks
    #   - songs = ID-jevi spojeni zarezom: "3135553,3135554"
    #   - access_token = deezer_token()
    #   - odgovor true → True; {"error": …} → ToolError
    raise NotImplementedError("TODO: add_tracks")


def main() -> None:
    """Run the server over stdio (what Claude Code / Desktop expect)."""
    mcp.run()
