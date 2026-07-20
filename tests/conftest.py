"""Shared fixtures for snypy-mcp tests."""

from __future__ import annotations


# Sample API response data used across tests (matches SnyPy API v1 serializers)
SAMPLE_SNIPPET = {
    "pk": 1,
    "url": "https://api.snypy.com/api/v1/snippet/1/",
    "title": "JWT Auth Middleware",
    "description": "Express middleware for JWT token validation",
    "visibility": "PRIVATE",
    "user": 1,
    "user_display": "testuser",
    "user_avatar": "https://gravatar.com/avatar/abc123?s=100",
    "created_date": "2025-01-15T10:30:00Z",
    "modified_date": "2025-01-15T10:30:00Z",
    "labels": [1, 3],
    "files": [
        {
            "pk": 10,
            "url": "https://api.snypy.com/api/v1/file/10/",
            "language": 2,
            "name": "auth.js",
            "content": "const jwt = require('jsonwebtoken');\n\nmodule.exports = (req, res, next) => {\n  const token = req.headers.authorization;\n  // verify token\n};",
            "created_date": "2025-01-15T10:30:00Z",
            "modified_date": "2025-01-15T10:30:00Z",
        }
    ],
    "team": None,
    "editable": True,
    "deletable": True,
    "favorite": False,
}

SAMPLE_SNIPPET_2 = {
    "pk": 2,
    "url": "https://api.snypy.com/api/v1/snippet/2/",
    "title": "Python Logger Setup",
    "description": "Standard logging configuration",
    "visibility": "PUBLIC",
    "user": 1,
    "user_display": "testuser",
    "user_avatar": "https://gravatar.com/avatar/abc123?s=100",
    "created_date": "2025-02-01T08:00:00Z",
    "modified_date": "2025-02-01T08:00:00Z",
    "labels": [2],
    "files": [
        {
            "pk": 20,
            "url": "https://api.snypy.com/api/v1/file/20/",
            "language": 3,
            "name": "logger.py",
            "content": "import logging\n\nlogging.basicConfig(level=logging.INFO)",
            "created_date": "2025-02-01T08:00:00Z",
            "modified_date": "2025-02-01T08:00:00Z",
        }
    ],
    "team": None,
    "editable": True,
    "deletable": True,
    "favorite": True,
}

SAMPLE_LABELS = [
    {"pk": 1, "name": "auth", "user": 1, "team": None, "snippet_count": 3},
    {"pk": 2, "name": "logging", "user": 1, "team": None, "snippet_count": 1},
    {"pk": 3, "name": "security", "user": 1, "team": None, "snippet_count": 2},
]

SAMPLE_LANGUAGES = [
    {"pk": 1, "name": "Python", "snippet_count": 5},
    {"pk": 2, "name": "JavaScript", "snippet_count": 3},
    {"pk": 3, "name": "TypeScript", "snippet_count": 2},
]

SAMPLE_TEAMS = [
    {"pk": 1, "name": "Backend Team", "users": [1, 2]},
    {"pk": 2, "name": "Frontend Team", "users": [1, 3]},
]
