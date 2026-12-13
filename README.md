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

<h3 align="center">Your ideas. Your football world. The AI knows the craft.</h3>

<p align="center">A toolbox for <b>Football Manager 27</b>: describe in plain language what you want to build and get a ready-to-load <code>.fmf</code> file.<br/>The plugin knows <b>how</b> things are done. <b>What</b> you make is up to you.</p>

<p align="center">
<a href="#-the-toolbox"><b>Toolbox</b></a> ·
<a href="#-what-it-sounds-like"><b>Examples</b></a> ·
<a href="#-get-started"><b>Get started</b></a> ·
<a href="#-where-things-stand"><b>Where things stand</b></a>
</p>

> [!IMPORTANT]
> **No ready-made content, no game data.** Everything is read from your own installation, on your own machine. The game's database is never modified.

## 🧰 The toolbox

<table>
<tr>
<td width="33%" valign="top" align="center"><h3>👤<br/>Players &amp; staff</h3>Create, change or remove: attributes, positions, contract, potential, history, injuries, relationships</td>
<td width="33%" valign="top" align="center"><h3>🛡️<br/>Clubs &amp; places</h3>Edit and rename clubs, stadiums, cities and competitions</td>
<td width="33%" valign="top" align="center"><h3>🏆<br/>Leagues &amp; cups</h3>Your own pyramids with promotion, relegation, regional groups, play-offs, dates</td>
</tr>
<tr>
<td width="33%" valign="top" align="center"><h3>🌍<br/>Nations</h3>Move clubs or revive a vanished nation, Europe included</td>
<td width="33%" valign="top" align="center"><h3>📰<br/>Media</h3>Newspapers, broadcasters, fan media and journalists</td>
<td width="33%" valign="top" align="center"><h3>📦<br/>Build &amp; check</h3>Create the <code>.fmf</code>, merge files, read conflicts and the error log</td>
</tr>
</table>

## 💬 What it sounds like

| You say | What happens |
|:--|:--|
| *Show me the squad of club X.* | All players of its teams, with date of birth and nationality |
| *How good is player Y, and what does he earn?* | Attributes, positions, ability and contract from your database |
| *Raise his finishing by two.* | Exactly that change goes into the file |
| *Create a 17-year-old striker for club X.* | A new player; whatever you leave open, the game fills |
| *Everyone born in these cities gets the nationality of country X.* | Many people at once |
| *Four divisions with promotion and relegation, plus a cup.* | A complete league system |
| *Invent a local newspaper for my town with me.* | A new paper with its journalists |
| *Remove everyone born from 2008 on.* | First the count, then your go-ahead |
| *Merge my two files.* | First the list of conflicts, then your decision |
| *I started a career with it. Were there errors?* | The game's error log, explained |

## 🌍 Example: bring a nation back

> 💬 *Revive South Yemen, give it its cities and clubs, and create two divisions and a cup.*

**[The whole example step by step →](docs/example-nation.md)**

The functions of this tool have already produced a complete file that restores **East Germany**: cities, clubs, four league levels, cup, super cup, European coefficients. That file is not part of the plugin.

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

### 3️⃣ Say what you want to build

At the start of every session the assistant asks where your game's user folder is and suggests the folders it finds. With several database versions installed (`2700` and newer) you pick one too.

> [!TIP]
> **Updating from an older version?** Run `/plugin marketplace update fm27-database-plugin` and restart Claude Code. Local caches rebuild themselves.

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

## 🧭 Where things stand

> [!NOTE]
> Early version. The newer building blocks (players and staff, media, regional groups with direct promotion, merging, removing people) pass automated tests but have not been tried in the game yet. The East Germany file has not been checked over several seasons either.

**Not possible yet**

- Creating new nations.
- Creating referees and agents (changing and removing works).
- Looking up media that exist only in the game's database.
- Mixing direct promotion and a play-off within one regional level.

<details>
<summary><b>What cannot be read</b></summary>

<br/>

- Staff attributes, contract clauses, preferred moves, injuries, history lists and club finances.
- Whether someone in a squad is on loan; contracts of loaned players are not verified.
- A few people and squad entries that cannot be matched safely. They are counted, not guessed.
- Editor data files (`.fmf`, media aside) and save games: lookups use the base database of your installation.

</details>

The first people or squad question takes a few minutes while a local cache is built.

## 📚 More

[Recipes](skills/fm27-editor/recipes.md) · [Technical reference](docs/reference.md)

---

<sub>Based on [fm27-editor-mcp](https://github.com/fmmodder/fm27-editor-mcp) by fmmodder (MIT), extended with database extension tools and packaged as a plugin. Not affiliated with Sports Interactive or SEGA.</sub>
