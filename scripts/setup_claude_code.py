"""One-step setup for Claude Code: build the caches, register the server, install the skill.

Run with the Python of the virtual environment in which this package is installed:
    python scripts/setup_claude_code.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills") / "fm27-editor" / "SKILL.md"
SERVER_NAME = "fm27-editor"


def main() -> int:
    server = [sys.executable, "-m", "fm27_editor_mcp.server"]
    print("1/3 Building local caches from your FM27 install ...")
    if subprocess.run([*server, "init"], cwd=ROOT).returncode != 0:
        print("Cache build failed. Check the errors above (see README: environment overrides).")
        return 1

    print("2/3 Installing the Claude Code skill ...")
    target = Path.home() / ".claude" / SKILL
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / SKILL, target)
    print(f"    {target}")

    print("3/3 Registering the MCP server ...")
    command = ["mcp", "add", "--scope", "user", SERVER_NAME, "--", *server]
    claude = shutil.which("claude")
    if claude is None or subprocess.run([claude, *command]).returncode != 0:
        print("Could not register automatically (already registered, or `claude` is not on PATH).")
        print("Run this yourself:", subprocess.list2cmdline(["claude", *command]))
        return 1

    print('Done. Start Claude Code and ask: "run env_status".')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
