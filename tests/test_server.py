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
