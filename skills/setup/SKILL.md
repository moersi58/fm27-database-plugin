---
name: setup
description: Use for the first-time setup of the fm27-database-builder plugin, after an update of it or of FM27, or when its tools are missing or report missing caches.
---

# Set up the FM27 editor tools

The plugin ships no game data. All indexes are built on this machine from the user's own FM27
and FM27 Editor installs.

1. Check that `uv` is available (`uv --version`). If not, ask the user to install it, then to
   restart Claude Code:
   - Windows: `winget install --id=astral-sh.uv -e`
   - macOS / Linux: see https://docs.astral.sh/uv/
2. Build the caches (takes a while; repeat after a game or plugin update with `--force`):

       uv run --project "${CLAUDE_PLUGIN_ROOT}" fm27-editor-mcp init

3. Show the result of `uv run --project "${CLAUDE_PLUGIN_ROOT}" fm27-editor-mcp status`.
   If a game or editor folder was not found, set the matching `FM27_*` variable from
   `${CLAUDE_PLUGIN_ROOT}/docs/reference.md` ("Path Auto-Detection & Environment Overrides").
4. If the `fm27-editor` MCP tools are not listed yet, ask the user to restart Claude Code.
