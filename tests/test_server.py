"""Tests for the MCP server tool/resource formatting logic."""

from __future__ import annotations

from snypy_mcp.server import _format_snippet_detail, _format_snippet_summary

from .conftest import SAMPLE_SNIPPET, SAMPLE_SNIPPET_2


def test_format_snippet_summary_basic():
    result = _format_snippet_summary(SAMPLE_SNIPPET)
    assert "[1]" in result
    assert "JWT Auth Middleware" in result
    assert "PRIVATE" in result
    assert "auth.js" in result


def test_format_snippet_summary_with_description():
    result = _format_snippet_summary(SAMPLE_SNIPPET)
    assert "Express middleware for JWT token validation" in result


def test_format_snippet_summary_labels():
    result = _format_snippet_summary(SAMPLE_SNIPPET)
    assert "Labels:" in result


def test_format_snippet_summary_no_team():
    result = _format_snippet_summary(SAMPLE_SNIPPET)
    assert "Team:" not in result


def test_format_snippet_summary_with_team():
    snippet = {**SAMPLE_SNIPPET, "team": 5}
    result = _format_snippet_summary(snippet)
    assert "Team: 5" in result


def test_format_snippet_detail_contains_code():
    result = _format_snippet_detail(SAMPLE_SNIPPET)
    assert "jwt = require" in result
    assert "```" in result


def test_format_snippet_detail_contains_metadata():
    result = _format_snippet_detail(SAMPLE_SNIPPET)
    assert "JWT Auth Middleware" in result
    assert "ID: 1" in result
    assert "PRIVATE" in result
    assert "auth.js" in result
    assert "Language ID: 2" in result


def test_format_snippet_detail_has_description():
    result = _format_snippet_detail(SAMPLE_SNIPPET)
    assert "Express middleware for JWT token validation" in result


def test_format_snippet_detail_has_dates():
    result = _format_snippet_detail(SAMPLE_SNIPPET)
    assert "Created:" in result
    assert "Modified:" in result


def test_format_snippet_summary_favorite():
    result = _format_snippet_summary(SAMPLE_SNIPPET_2)
    assert "[2]" in result
    assert "Python Logger Setup ★" in result
    assert "PUBLIC" in result


def test_format_snippet_summary_not_favorite_has_no_star():
    result = _format_snippet_summary(SAMPLE_SNIPPET)
    assert "★" not in result


def test_format_snippet_summary_author():
    result = _format_snippet_summary(SAMPLE_SNIPPET)
    assert "Author: testuser" in result


async def test_resources_are_listed_and_readable():
    from snypy_mcp.server import mcp

    uris = {str(resource.uri) for resource in await mcp.list_resources()}
    assert uris == {"snypy://recent", "snypy://favorites"}
    assert await mcp.list_resource_templates() == []


FOREIGN_SNIPPET = {**SAMPLE_SNIPPET_2, "pk": 9, "user": 7, "title": "Public of someone else", "visibility": "PUBLIC"}
TEAM_SNIPPET = {**SAMPLE_SNIPPET_2, "pk": 10, "user": 7, "team": 2, "title": "Team snippet"}


class FakeClient:
    async def search_snippets(self, **kwargs):
        return [SAMPLE_SNIPPET, FOREIGN_SNIPPET, TEAM_SNIPPET]

    async def get_snippet(self, snippet_id):
        return {9: FOREIGN_SNIPPET, 1: SAMPLE_SNIPPET}[snippet_id]

    async def get_scope(self):
        return 1, {2}


def _use_fake_client(monkeypatch):
    monkeypatch.setattr("snypy_mcp.server._get_client", lambda ctx: FakeClient())


def test_is_own():
    from snypy_mcp.server import _is_own

    assert _is_own(SAMPLE_SNIPPET, 1, set())
    assert _is_own(TEAM_SNIPPET, 1, {2})
    assert not _is_own(FOREIGN_SNIPPET, 1, {2})
    assert not _is_own(SAMPLE_SNIPPET, None, set())


async def test_search_leaves_out_public_snippets_of_others(monkeypatch):
    from snypy_mcp.server import search_snippets

    _use_fake_client(monkeypatch)
    result = await search_snippets(query="")

    assert "JWT Auth Middleware" in result
    assert "Team snippet" in result
    assert "Public of someone else" not in result
    assert "1 public snippet(s) of other users also match" in result


async def test_search_marks_public_snippets_of_others(monkeypatch):
    from snypy_mcp.server import FOREIGN_NOTE, search_snippets

    _use_fake_client(monkeypatch)
    result = await search_snippets(query="", include_public=True)

    assert "Public of someone else" in result
    assert result.count(FOREIGN_NOTE) == 1


async def test_get_snippet_marks_public_snippets_of_others(monkeypatch):
    from snypy_mcp.server import FOREIGN_NOTE, get_snippet

    _use_fake_client(monkeypatch)

    assert FOREIGN_NOTE in await get_snippet(snippet_id=9)
    assert FOREIGN_NOTE not in await get_snippet(snippet_id=1)


async def test_recent_resource_lists_own_snippets_only(monkeypatch):
    from snypy_mcp.server import recent_snippets

    monkeypatch.setattr("snypy_mcp.server.mcp.get_context", lambda: None)
    _use_fake_client(monkeypatch)
    result = await recent_snippets()

    assert "JWT Auth Middleware" in result
    assert "Public of someone else" not in result
