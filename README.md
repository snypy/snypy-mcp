# Snypy MCP Server

> **Status: in development** — not yet published to PyPI. Install from source.

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io) server that connects AI assistants to your [Snypy](https://snypy.com) code snippet library. Search, retrieve, and create snippets directly from Claude Desktop, Cursor, Windsurf, and other MCP-compatible clients.

## Features

- **Search snippets** by keyword, language, label, or team
- **Retrieve snippet details** including full source code
- **Create new snippets** with language, labels, and team support
- **Browse labels, languages, and teams** for filtering
- **Team snippet access** for collaborative workflows
- **Resources** for recent and favorite snippets
- **Prompt templates** for common snippet workflows

## Requirements

- Python 3.10+
- A Snypy account with an API token

## Installation

### From source

```bash
git clone https://github.com/snypy/snypy-mcp.git
cd snypy-mcp
pip install -e .
```

## Configuration

### Environment variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SNYPY_API_TOKEN` | Yes | — | Your Snypy API authentication token |
| `SNYPY_BASE_URL` | No | `https://api.snypy.com` | Base URL of your Snypy API instance |

To obtain a token, use the login endpoint (a token management UI is planned):

```bash
curl -X POST https://api.snypy.com/api/v1/auth/token/login \
  -H "Content-Type: application/json" \
  -d '{"username": "your-user", "password": "your-password"}'
```

### Claude Desktop

Add to your Claude Desktop configuration file (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "snypy": {
      "command": "snypy-mcp",
      "env": {
        "SNYPY_API_TOKEN": "your-token-here"
      }
    }
  }
}
```

### For local development

```json
{
  "mcpServers": {
    "snypy": {
      "command": "uv",
      "args": ["--directory", "/path/to/snypy-mcp", "run", "snypy-mcp"],
      "env": {
        "SNYPY_API_TOKEN": "your-token-here"
      }
    }
  }
}
```

### Self-hosted Snypy

If you run your own Snypy instance, point `SNYPY_BASE_URL` at its API host:

```json
{
  "mcpServers": {
    "snypy": {
      "command": "snypy-mcp",
      "env": {
        "SNYPY_API_TOKEN": "your-token-here",
        "SNYPY_BASE_URL": "https://snypy-api.yourcompany.com"
      }
    }
  }
}
```

## Available Tools

### `search_snippets`
Search for code snippets by keyword, language, label, or team.

**Parameters:**
- `query` (string, required) — Search term
- `language_id` (int, optional) — Filter by language ID
- `label_id` (int, optional) — Filter by label ID
- `team_id` (int, optional) — Filter within a team
- `visibility` (string, optional) — `"PUBLIC"` or `"PRIVATE"`
- `favorites_only` (bool, optional) — Only return favorites
- `limit` (int, optional) — Max results (default 10, max 50)

### `get_snippet`
Retrieve full details of a snippet including file contents.

**Parameters:**
- `snippet_id` (int, required) — The snippet ID

### `create_snippet`
Create a new code snippet.

**Parameters:**
- `title` (string, required) — Snippet title
- `filename` (string, required) — Filename (e.g. `"main.py"`)
- `code` (string, required) — Source code content
- `language_id` (int, required) — Language ID
- `description` (string, optional) — Description
- `visibility` (string, optional) — `"PUBLIC"` or `"PRIVATE"` (default `"PRIVATE"`)
- `label_ids` (list[int], optional) — Label IDs to tag the snippet
- `team_id` (int, optional) — Team to associate with

### `list_labels`
List available labels/tags.

**Parameters:**
- `team_id` (int, optional) — Filter to a specific team

### `list_languages`
List available programming languages and their IDs.

**Parameters:**
- `query` (string, optional) — Filter languages by name

### `list_teams`
List teams the current user belongs to.

### `list_team_snippets`
List all snippets shared with a specific team.

**Parameters:**
- `team_id` (int, required) — Team ID
- `limit` (int, optional) — Max results (default 20, max 50)

## Resources

| URI | Description |
|-----|-------------|
| `snypy://recent` | Your most recently modified snippets |
| `snypy://favorites` | Your favorited snippets |

## Prompts

### `find_and_apply_snippet`
Search for a relevant snippet and get guidance on how to apply it.

**Arguments:**
- `task_description` — What you're trying to accomplish
- `programming_language` — Target language

### `save_snippet_from_conversation`
Save code from the current conversation as a snippet.

**Arguments:**
- `code` — The code to save
- `context` — Description of what the code does

## Usage Examples

Once configured, you can interact with Snypy through your AI assistant:

> "Search my snippets for authentication middleware"

> "Find Python snippets tagged with 'logging'"

> "Save this function as a snippet called 'retry decorator' in Python"

> "Show me all snippets shared with the Backend Team"

> "What languages do I have snippets in?"

## Development

```bash
git clone https://github.com/snypy/snypy-mcp.git
cd snypy-mcp
pip install -e ".[dev]"
pytest
```

### Testing with MCP Inspector

```bash
SNYPY_API_TOKEN=your-token mcp dev src/snypy_mcp/server.py
```

## License

MIT
