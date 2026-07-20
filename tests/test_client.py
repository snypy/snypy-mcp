"""Tests for the Snypy API client."""

from __future__ import annotations

import httpx
import pytest
import respx

from snypy_mcp.client import SnyPyClient

from .conftest import (
    SAMPLE_LABELS,
    SAMPLE_LANGUAGES,
    SAMPLE_SNIPPET,
    SAMPLE_SNIPPET_2,
    SAMPLE_TEAMS,
)

BASE_URL = "https://api.snypy.com"


@pytest.fixture
async def aclient():
    c = SnyPyClient(base_url=BASE_URL, token="test-token-123")
    yield c
    await c.close()


# ------------------------------------------------------------------
# Snippet endpoints
# ------------------------------------------------------------------


@respx.mock
@pytest.mark.asyncio
async def test_search_snippets(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/snippet/").mock(
        return_value=httpx.Response(200, json=[SAMPLE_SNIPPET, SAMPLE_SNIPPET_2])
    )

    data = await aclient.search_snippets(query="jwt")

    assert route.called
    assert len(data) == 2
    assert data[0]["title"] == "JWT Auth Middleware"


@respx.mock
@pytest.mark.asyncio
async def test_search_snippets_with_filters(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/snippet/").mock(
        return_value=httpx.Response(200, json=[SAMPLE_SNIPPET])
    )

    data = await aclient.search_snippets(
        query="auth",
        language=2,
        team=1,
        visibility="PRIVATE",
    )

    assert route.called
    assert len(data) == 1
    # Verify query params were passed
    request = route.calls[0].request
    assert "search=auth" in str(request.url)
    assert "files__language=2" in str(request.url)
    assert "team=1" in str(request.url)
    assert "visibility=PRIVATE" in str(request.url)


@respx.mock
@pytest.mark.asyncio
async def test_search_snippets_repeats_label_params(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/snippet/").mock(
        return_value=httpx.Response(200, json=[])
    )

    await aclient.search_snippets(labels=[1, 3])

    request = route.calls[0].request
    assert "labels=1" in str(request.url)
    assert "labels=3" in str(request.url)


@respx.mock
@pytest.mark.asyncio
async def test_search_snippets_extra_filters(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/snippet/").mock(
        return_value=httpx.Response(200, json=[])
    )

    await aclient.search_snippets(labeled=True, team_is_null=True, user=7, favorite=True)

    request = route.calls[0].request
    assert "labeled=true" in str(request.url)
    assert "team_is_null=true" in str(request.url)
    assert "user=7" in str(request.url)
    assert "favorite=true" in str(request.url)


@respx.mock
@pytest.mark.asyncio
async def test_get_snippet(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/snippet/1/").mock(
        return_value=httpx.Response(200, json=SAMPLE_SNIPPET)
    )

    data = await aclient.get_snippet(1)

    assert route.called
    assert data["pk"] == 1
    assert data["title"] == "JWT Auth Middleware"
    assert len(data["files"]) == 1


@respx.mock
@pytest.mark.asyncio
async def test_get_snippet_not_found(aclient: SnyPyClient):
    respx.get(f"{BASE_URL}/api/v1/snippet/999/").mock(
        return_value=httpx.Response(404, json={"detail": "Not found."})
    )

    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        await aclient.get_snippet(999)
    assert exc_info.value.response.status_code == 404


@respx.mock
@pytest.mark.asyncio
async def test_create_snippet(aclient: SnyPyClient):
    created = {**SAMPLE_SNIPPET, "pk": 99, "title": "New Snippet"}
    route = respx.post(f"{BASE_URL}/api/v1/snippet/").mock(
        return_value=httpx.Response(201, json=created)
    )

    data = await aclient.create_snippet(
        title="New Snippet",
        files=[{"name": "main.py", "language": 1, "content": "print('hello')"}],
        description="A test snippet",
        visibility="PRIVATE",
    )

    assert route.called
    assert data["pk"] == 99
    assert data["title"] == "New Snippet"


@respx.mock
@pytest.mark.asyncio
async def test_update_snippet(aclient: SnyPyClient):
    updated = {**SAMPLE_SNIPPET, "title": "Updated Title"}
    route = respx.patch(f"{BASE_URL}/api/v1/snippet/1/").mock(
        return_value=httpx.Response(200, json=updated)
    )

    data = await aclient.update_snippet(1, title="Updated Title")

    assert route.called
    assert data["title"] == "Updated Title"


@respx.mock
@pytest.mark.asyncio
async def test_delete_snippet(aclient: SnyPyClient):
    route = respx.delete(f"{BASE_URL}/api/v1/snippet/1/").mock(
        return_value=httpx.Response(204)
    )

    await aclient.delete_snippet(1)
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_favorite_snippet(aclient: SnyPyClient):
    route = respx.post(f"{BASE_URL}/api/v1/snippet/1/favorite/").mock(
        return_value=httpx.Response(
            201, json={"pk": 1, "url": f"{BASE_URL}/api/v1/snippet/1/"}
        )
    )

    data = await aclient.favorite_snippet(1)

    assert route.called
    assert data["pk"] == 1


# ------------------------------------------------------------------
# Label endpoints
# ------------------------------------------------------------------


@respx.mock
@pytest.mark.asyncio
async def test_list_labels(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/label/").mock(
        return_value=httpx.Response(200, json=SAMPLE_LABELS)
    )

    data = await aclient.list_labels()

    assert route.called
    assert len(data) == 3
    assert data[0]["name"] == "auth"


@respx.mock
@pytest.mark.asyncio
async def test_list_labels_with_filters(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/label/").mock(
        return_value=httpx.Response(200, json=[SAMPLE_LABELS[0]])
    )

    await aclient.list_labels(query="auth", team=1, user=2)

    request = route.calls[0].request
    assert "search=auth" in str(request.url)
    assert "team=1" in str(request.url)
    assert "user=2" in str(request.url)


# ------------------------------------------------------------------
# Language endpoints
# ------------------------------------------------------------------


@respx.mock
@pytest.mark.asyncio
async def test_list_languages(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/language/").mock(
        return_value=httpx.Response(200, json=SAMPLE_LANGUAGES)
    )

    data = await aclient.list_languages()

    assert route.called
    assert len(data) == 3


@respx.mock
@pytest.mark.asyncio
async def test_list_languages_with_search(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/language/").mock(
        return_value=httpx.Response(200, json=[SAMPLE_LANGUAGES[0]])
    )

    await aclient.list_languages(query="python")

    assert route.called
    request = route.calls[0].request
    assert "search=python" in str(request.url)


# ------------------------------------------------------------------
# Team endpoints
# ------------------------------------------------------------------


@respx.mock
@pytest.mark.asyncio
async def test_list_teams(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/team/").mock(
        return_value=httpx.Response(200, json=SAMPLE_TEAMS)
    )

    data = await aclient.list_teams()

    assert route.called
    assert len(data) == 2


# ------------------------------------------------------------------
# User endpoints
# ------------------------------------------------------------------


@respx.mock
@pytest.mark.asyncio
async def test_get_current_user(aclient: SnyPyClient):
    user_data = {
        "pk": 1,
        "username": "testuser",
        "email": "test@example.com",
        "is_staff": False,
        "avatar": "https://gravatar.com/avatar/abc123?s=100",
    }
    route = respx.get(f"{BASE_URL}/api/v1/user/current/").mock(
        return_value=httpx.Response(200, json=user_data)
    )

    data = await aclient.get_current_user()

    assert route.called
    assert data["username"] == "testuser"


# ------------------------------------------------------------------
# Auth header
# ------------------------------------------------------------------


@respx.mock
@pytest.mark.asyncio
async def test_auth_header_sent(aclient: SnyPyClient):
    route = respx.get(f"{BASE_URL}/api/v1/snippet/").mock(
        return_value=httpx.Response(200, json=[])
    )

    await aclient.search_snippets()

    request = route.calls[0].request
    assert request.headers["authorization"] == "Token test-token-123"
