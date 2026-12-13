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

<p align="center">Explore your Football Manager 27 database and build your own extensions and league systems just by describing them to an AI assistant: as a plugin for Claude Code, or as an MCP server for GPT via Codex CLI.</p>

<p align="center">
<a href="#-what-you-can-do"><b>Features</b></a> ·
<a href="#-look-things-up"><b>Look things up</b></a> ·
<a href="#-get-started"><b>Get started</b></a> ·
<a href="#-good-to-know"><b>Good to know</b></a>
</p>

> [!IMPORTANT]
> **No database changes and no game data included.** Everything is read from your own installation, on your own machine. Your game files are never modified.

> [!NOTE]
> Early version: the newest features, including names, squads and club details, have not been fully tested yet.

## ✨ What you can do

<table>
<tr>
<td width="33%" valign="top" align="center"><h3>🔎<br/>Explore</h3>Players, squads, clubs, stadiums and competitions</td>
<td width="33%" valign="top" align="center"><h3>✏️<br/>Edit</h3>Rename clubs, stadiums, cities and competitions</td>
<td width="33%" valign="top" align="center"><h3>🏆<br/>Leagues</h3>Promotion, relegation and cups</td>
</tr>
<tr>
<td width="33%" valign="top" align="center"><h3>🌍<br/>Nations</h3>Move clubs or revive a vanished nation</td>
<td width="33%" valign="top" align="center"><h3>👥<br/>People</h3>Change many at once, e.g. nationality by birthplace</td>
<td width="33%" valign="top" align="center"><h3>📦<br/>Build</h3>A ready-to-load <code>.fmf</code> file, then read the game's error log</td>
</tr>
</table>

## 🔎 Look things up

| | You get |
|:--|:--|
| 🧑 **People** | First and last name, date of birth, nationality, birthplace. Search by name, nationality or where someone was born |
| 👕 **Squads** | All players in a club's teams |
| 🛡️ **Clubs** | City, stadium, reputation, league |
| 🏟️ **Stadiums** | City, capacity, seats, expansion and used capacity |
| 🏆 **Competitions** | Level in the pyramid and reputation |

> 💬 *Show me the squad of club X.*
>
> 💬 *Find everyone called Y from nation Z.*
>
> 💬 *How big is the stadium of club X, and which league level do they play in?*

**Where does your game keep its files?** At the start of every session the assistant asks for the game's user folder, the one that holds `editor data`. It suggests the folders it finds, and you can type another path.

**Several database versions installed?** The assistant lists them and asks you which one to read (FM27 versions `2700` and newer). The choice lasts for the session.

<details>
<summary><b>What cannot be read</b></summary>

<br/>

- Player attributes, positions, contracts and club finances.
- Whether someone in a squad is on loan.
- A few people and squad entries that cannot be matched safely. They are counted, not guessed.
- Editor data files (`.fmf`) and save games: only the base database of your installation is read.

</details>

## 🌍 Example: bring a nation back

> 💬 *Revive South Yemen, give it its cities and clubs, and create two divisions and a cup.*

**[The whole example step by step →](docs/example-nation.md)**

## ✅ What already works

The functions of this tool have already produced a complete file that restores **East Germany**.
That file is not part of the plugin.

| Built with it | How you could ask |
|:--|:--|
| 🌍 Vanished nation revived, with European coefficients | *Revive country X and make it a member in Europe.* |
| 🏙️ Cities assigned to the country | *Assign all cities in this area to country X.* |
| 👕 Clubs moved, reserve sides included | *Move these clubs to country X, reserves too.* |
| 🏆 Four league levels, cup, super cup, reserve league | *Create four divisions with promotion and relegation, a cup and a super cup.* |
| 📅 Season dates, transfer windows, winter break | *Winter break from mid December to mid February.* |
| ✏️ Club, stadium and competition renamed | *Rename the stadium of club X.* |
| 👥 Nationality changed by birthplace | *Everyone born in these cities gets the nationality of country X.* |

*"Built with it" means the file was produced this way. Not every item has been verified over several
seasons in the game.*

**🧪 New and not yet tried:** people search by name, squads, club and stadium details, the direct way
from a change to an `.fmf`, reading the error log, creating and changing newspapers, broadcasters,
fan media and journalists, creating and changing players and staff, reading a player's attributes, positions and contract, regional divisions with direct promotion, and merging several `.fmf` files
with a list of conflicts.

**⛔ Not in the plugin yet:** looking up media that only exist in the game's own database, and mixing
direct promotion with a playoff in one regional level.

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

## 🧭 Good to know

- New nations and new people cannot be created.
- The first people or squad question takes about a minute while a local cache is built.
- The people search can miss some.
- Regional divisions only come with a promotion playoff.
- At the start of each session the assistant asks where the game's user folder is. The folder set in the game is suggested.

## 📚 More

[Recipes](skills/fm27-editor/recipes.md) · [Technical reference](docs/reference.md)

---

<sub>Based on [fm27-editor-mcp](https://github.com/fmmodder/fm27-editor-mcp) by fmmodder (MIT), extended with database extension tools and packaged as a plugin. Not affiliated with Sports Interactive or SEGA.</sub>
