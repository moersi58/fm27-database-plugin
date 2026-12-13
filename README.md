<p align="center"><img src="docs/img/header-en.svg" alt="FM27 Database Builder" width="100%"></p>

<p align="center">
<a href="README.md"><img src="https://img.shields.io/badge/ENGLISH-127a4a?style=for-the-badge" alt="English"></a>
<a href="README.de.md"><img src="https://img.shields.io/badge/DEUTSCH-6e7681?style=for-the-badge" alt="Deutsch"></a>
</p>

<div align="center">

![FM27](https://img.shields.io/badge/Football%20Manager-27-127a4a)
![Claude Code](https://img.shields.io/badge/Claude%20Code-Plugin-d97757)
![Codex CLI](https://img.shields.io/badge/Codex%20CLI-MCP-10a37f)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab)
![MIT](https://img.shields.io/badge/License-MIT-lightgrey)

</div>

<p align="center">Build your own Football Manager 27 database extensions and league systems just by describing them to an AI assistant: as a plugin for Claude Code, or as an MCP server for GPT via Codex CLI.</p>

> [!IMPORTANT]
> **No database changes and no game data included.** Everything is read from your own installation, on your own machine.

> [!NOTE]
> Early version: the newest features have not been fully tested in the game yet.

## ✨ What you can do

<table>
<tr>
<td width="33%" valign="top" align="center"><h3>✏️<br/>Edit</h3>Rename clubs, stadiums, cities and competitions</td>
<td width="33%" valign="top" align="center"><h3>🏆<br/>Leagues</h3>Promotion, relegation and cups</td>
<td width="33%" valign="top" align="center"><h3>🌍<br/>Nations</h3>Move clubs or revive a vanished nation</td>
</tr>
<tr>
<td width="33%" valign="top" align="center"><h3>👥<br/>People</h3>Change many at once, e.g. nationality by birthplace</td>
<td width="33%" valign="top" align="center"><h3>📦<br/>Build</h3>A ready-to-load <code>.fmf</code> file</td>
<td width="33%" valign="top" align="center"><h3>🩺<br/>Debug</h3>Read the game's error log afterwards</td>
</tr>
</table>

## ⚙️ How it works

```mermaid
flowchart LR
    A(["💬 You describe it"]) --> B["🔎 The AI looks up<br/>your database"] --> C["📦 Builds the .fmf"] --> D(["⚽ You play it in FM27"])
    D -- "Error log" --> B
```

## 🚀 Get started

### What you need

- Football Manager 27 and the FM27 Editor (your own copies, Steam)
- [Claude Code](https://claude.com/claude-code)
- [uv](https://docs.astral.sh/uv/) &nbsp;(Windows: `winget install --id=astral-sh.uv -e`)

The steps below are for Claude Code. For GPT see [GPT / Codex CLI](#-gpt--codex-cli).

### 1️⃣ Install the plugin (in Claude Code)

```text
/plugin marketplace add moersi58/fm27-database-plugin
/plugin install fm27-database-plugin@fm27-database-plugin
```

### 2️⃣ Restart Claude Code and say **“set up the FM27 editor”**

### 3️⃣ Ask for what you want

> 💬 *Rename club X and build it as an .fmf.*
>
> 💬 *Create a second-tier league for nation X with 16 clubs.*
>
> 💬 *I started a career with the file. What does the game log say?*

## 🤖 GPT / Codex CLI

The tools are a standard MCP server, so they are not tied to Claude. The plugin install above is for Claude Code only; with OpenAI's Codex CLI you add the server yourself. Not tested with Codex yet.

Download and set up once:

```powershell
git clone https://github.com/moersi58/fm27-database-plugin.git
```
```powershell
uv run --project fm27-database-plugin fm27-editor-mcp init
```

Then add this to `~/.codex/config.toml`, with your own path:

```toml
[mcp_servers.fm27-editor]
command = "uv"
args = ["run", "--project", "C:\\path\\to\\fm27-database-plugin", "fm27-editor-mcp"]
```

Tell it to read `skills/fm27-editor/SKILL.md` and `recipes.md` from that folder first. The ChatGPT app cannot start local servers directly, see the [technical reference](docs/reference.md).

## 🧭 Good to know

- New nations and new people cannot be created.
- The people search can miss some.
- Regional divisions only come with a promotion playoff.

## 📚 More

[Recipes](skills/fm27-editor/recipes.md) · [Technical reference](docs/reference.md)

---

<sub>Based on [fm27-editor-mcp](https://github.com/fmmodder/fm27-editor-mcp) by fmmodder (MIT), extended with database extension tools and packaged as a plugin. Not affiliated with Sports Interactive or SEGA.</sub>
