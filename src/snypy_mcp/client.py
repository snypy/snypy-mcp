"""HTTP client for the Snypy REST API."""

from __future__ import annotations

from typing import Any

import httpx


class SnyPyClient:
    """Async HTTP client wrapping the Snypy REST API (v1).

    List endpoints return plain JSON arrays (the API is not paginated).
    """

    def __init__(self, base_url: str, token: str, timeout: float = 30.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={
                "Authorization": f"Token {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=timeout,
        )

        self._scope: tuple[int | None, set[int]] | None = None

    async def close(self) -> None:
        await self._client.aclose()

    # ------------------------------------------------------------------
    # Snippets
    # ------------------------------------------------------------------

    async def search_snippets(
        self,
        *,
        query: str | None = None,
        labels: list[int] | None = None,
        labeled: bool | None = None,
        language: int | None = None,
        team: int | None = None,
        team_is_null: bool | None = None,
        user: int | None = None,
        visibility: str | None = None,
        favorite: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Search / list snippets with optional filters.

        Returns the list of snippet dicts.
        """
        params: dict[str, Any] = {}
        if query:
            params["search"] = query
        if labels:
            params["labels"] = labels  # repeated query param
        if labeled is not None:
            params["labeled"] = str(labeled).lower()
        if language is not None:
            params["files__language"] = language
        if team is not None:
            params["team"] = team
        if team_is_null is not None:
            params["team_is_null"] = str(team_is_null).lower()
        if user is not None:
            params["user"] = user
        if visibility is not None:
            params["visibility"] = visibility.upper()
        if favorite is not None:
            params["favorite"] = str(favorite).lower()

        resp = await self._client.get("/api/v1/snippet/", params=params)
        resp.raise_for_status()
        return resp.json()

    async def get_snippet(self, snippet_id: int) -> dict[str, Any]:
        """Retrieve a single snippet by primary key."""
        resp = await self._client.get(f"/api/v1/snippet/{snippet_id}/")
        resp.raise_for_status()
        return resp.json()

    async def create_snippet(
        self,
        *,
        title: str,
        files: list[dict[str, Any]],
        description: str = "",
        visibility: str = "PRIVATE",
        labels: list[int] | None = None,
        team: int | None = None,
    ) -> dict[str, Any]:
        """Create a new snippet with nested files."""
        payload: dict[str, Any] = {
            "title": title,
            "description": description,
            "visibility": visibility.upper(),
            "files": files,
        }
        if labels:
            payload["labels"] = labels
        if team is not None:
            payload["team"] = team

        resp = await self._client.post("/api/v1/snippet/", json=payload)
        resp.raise_for_status()
        return resp.json()

    async def update_snippet(
        self,
        snippet_id: int,
        **fields: Any,
    ) -> dict[str, Any]:
        """Partially update a snippet."""
        resp = await self._client.patch(
            f"/api/v1/snippet/{snippet_id}/",
            json=fields,
        )
        resp.raise_for_status()
        return resp.json()

    async def delete_snippet(self, snippet_id: int) -> None:
        """Delete a snippet."""
        resp = await self._client.delete(f"/api/v1/snippet/{snippet_id}/")
        resp.raise_for_status()

    async def favorite_snippet(self, snippet_id: int) -> dict[str, Any]:
        """Toggle favorite on a snippet. Returns the favorite action payload."""
        resp = await self._client.post(f"/api/v1/snippet/{snippet_id}/favorite/")
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # Labels
    # ------------------------------------------------------------------

    async def list_labels(
        self,
        *,
        query: str | None = None,
        team: int | None = None,
        user: int | None = None,
    ) -> list[dict[str, Any]]:
        """List labels, optionally filtered by search term, team, or user."""
        params: dict[str, Any] = {}
        if query:
            params["search"] = query
        if team is not None:
            params["team"] = team
        if user is not None:
            params["user"] = user
        resp = await self._client.get("/api/v1/label/", params=params)
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # Languages
    # ------------------------------------------------------------------

    async def list_languages(
        self,
        *,
        query: str | None = None,
    ) -> list[dict[str, Any]]:
        """List available programming languages."""
        params: dict[str, Any] = {}
        if query:
            params["search"] = query
        resp = await self._client.get("/api/v1/language/", params=params)
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # Teams
    # ------------------------------------------------------------------

    async def list_teams(
        self,
        *,
        query: str | None = None,
    ) -> list[dict[str, Any]]:
        """List teams the current user belongs to."""
        params: dict[str, Any] = {}
        if query:
            params["search"] = query
        resp = await self._client.get("/api/v1/team/", params=params)
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # User
    # ------------------------------------------------------------------

    async def get_current_user(self) -> dict[str, Any]:
        """Retrieve the currently authenticated user profile."""
        resp = await self._client.get("/api/v1/user/current/")
        resp.raise_for_status()
        return resp.json()

    async def get_scope(self) -> tuple[int | None, set[int]]:
        """Return the id of the current user and the ids of their teams (cached)."""
        if self._scope is None:
            user = await self.get_current_user()
            teams = await self.list_teams()
            self._scope = (user.get("pk"), {team["pk"] for team in teams})
        return self._scope
