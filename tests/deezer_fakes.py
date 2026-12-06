"""Fake Deezer payloads and small helpers shared by the tests.

Payload shapes were copied from real api.deezer.com responses (trimmed).
"""

from urllib.parse import parse_qsl

import httpx
import pytest

# Mark for tests whose tool body is still a TODO. xfail_strict is on, so once
# your implementation makes such a test pass, pytest fails with XPASS(strict):
# that is the signal to delete the @todo line above that test.
todo = pytest.mark.xfail(reason="tool body is still TODO in server.py")


def deezer_error(message: str, code: int, type_: str = "OAuthException") -> dict:
    """Deezer reports errors with HTTP 200 and this body."""
    return {"error": {"type": type_, "message": message, "code": code}}


INVALID_TOKEN = deezer_error("Invalid OAuth access token.", 300)
NO_DATA = deezer_error("no data", 800, "DataException")

SEARCH_RESPONSE = {
    "data": [
        {
            "id": 136889400,
            "title": "Starboy",
            "link": "https://www.deezer.com/track/136889400",
            "duration": 230,
            "rank": 975897,
            "preview": "https://cdnt-preview.dzcdn.net/...mp3",
            "type": "track",
            "artist": {"id": 4050205, "name": "The Weeknd", "type": "artist"},
            "album": {"id": 14652356, "title": "Starboy", "type": "album"},
        },
        {
            "id": 67238732,
            "title": "Instant Crush (feat. Julian Casablancas)",
            "link": "https://www.deezer.com/track/67238732",
            "duration": 337,
            "rank": 972797,
            "preview": "https://cdnt-preview.dzcdn.net/...mp3",
            "type": "track",
            "artist": {"id": 27, "name": "Daft Punk", "type": "artist"},
            "album": {"id": 6575789, "title": "Random Access Memories", "type": "album"},
        },
    ],
    "total": 300,
    "next": "https://api.deezer.com/search?q=daft%20punk&limit=2&index=2",
}

# What search_track must return for SEARCH_RESPONSE.
SEARCH_TRACKS = [
    {
        "id": 136889400,
        "title": "Starboy",
        "artist": "The Weeknd",
        "album": "Starboy",
        "duration": 230,
        "link": "https://www.deezer.com/track/136889400",
    },
    {
        "id": 67238732,
        "title": "Instant Crush (feat. Julian Casablancas)",
        "artist": "Daft Punk",
        "album": "Random Access Memories",
        "duration": 337,
        "link": "https://www.deezer.com/track/67238732",
    },
]


def sent_params(request: httpx.Request) -> dict[str, str]:
    """Parameters the tool sent, from the query string and a form body alike.

    Deezer accepts both, so the tests do not care which one you use.
    """
    params = dict(request.url.params)
    if request.headers.get("content-type", "").startswith(
        "application/x-www-form-urlencoded"
    ):
        params.update(parse_qsl(request.content.decode()))
    return params
