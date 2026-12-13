# Technical reference

[← Back to the start page](../README.md)

Standalone MCP server and Python tools to build, check, and pack **Football Manager 27** (`.fmf`) editor data from JSON/CSV or XML, with no Editor GUI needed.

## What it does

- **Base-DB lookup (`db_lookup`, `db_free_ids`, `pack_preflight_country`)**: Indexes `lang_db.dat`, `client_db.dat`, and `server_db.dat` (`table_24`) into a local SQLite cache, storing each club's base `division_dbid` plus `continent_dbid` and `extinct_national_team` on nations. Nation-slot checks flag blocked IDs and forbid ADDR rows on nations.
- **Live schema lookup (`schema_find`, `schema_node`, `schema_tree`)**: Parses FM27's own `data/format.fmf` and `shared/data/editor.fmf` so agents use real field IDs, enums, and DB column codes.
- **League & entity compiler (`pyramid_compile`, `db_compile_changes`)**: Turns a `pyramid.json` bundle (tiers, pro/rel, cups, custom clubs and leagues, optional CSVs) into FM27 import XML with built-in **L1 schema** and **L2.5 semantic** checks.
- **Standalone `.fmf` compiler (`compile_fmf`, `fmf_inspect`, `pack_preflight_packs`, `europe_bundle`)**: Packs XML straight into a loadable `afe.` v8 `.fmf` (`cbd.` v6 TLV + `_data/details.aom` v4 with fresh AES-128-CTR keys), checks it by read-back, inspects `rlgr`, `PLgn`, `meta_verf`, `fles_count`, and `fles_comps`, catches multi-pack clashes, and builds a Europe add-on from 1 or 2 domestic packs.
- **Safe plan/apply workflow (`data_get`, `data_set`, `plan_verify`, `plan_apply`, `plan_revert`)**: Surgical, hash-locked XML mutations with pre-image backups and rollback.
- **Sync to FM27 (`sync_to_game`, `list_editor_data`)**: Copies compiled `.fmf` packs into FM27's `editor data` folder.

## Prerequisites

- Python 3.11+ (`cryptography` and `zstandard` install automatically via `pip`, with no system `zstd` CLI required)
- A legally owned local install of **Football Manager 27** and **Football Manager 27 Editor** via Steam

## Install by Operating System

### Windows 10 / 11

```powershell
git clone https://github.com/moersi58/fm27-database-plugin.git
cd fm27-database-plugin
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .

fm27-editor-mcp init
fm27-editor-mcp status
```

### macOS (Apple Silicon & Intel)

```bash
git clone https://github.com/moersi58/fm27-database-plugin.git
cd fm27-database-plugin
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

fm27-editor-mcp init
fm27-editor-mcp status
```

Note for macOS: base-DB lookup, schema introspection, surgical XML editing, and `pyramid_compile` (XML output) run natively on macOS. Extracting the binary XML-to-4CC table for direct `.fmf` compilation (`xml_binary_map.py`) currently reads the Windows/Linux x64 PE `editor.exe`, so macOS users compiling directly to `.fmf` can either point `FM27_EDITOR_EXE` at a Windows x64 `editor.exe` or import the compiled XML into Editor 27.

### Ubuntu / Debian

```bash
sudo apt update && sudo apt install -y python3 python3-venv python3-pip
git clone https://github.com/moersi58/fm27-database-plugin.git
cd fm27-database-plugin
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

fm27-editor-mcp init
fm27-editor-mcp status
```

Works with native Steam (`~/.local/share/Steam`), Flatpak Steam, and Ubuntu Snap Steam (`~/snap/steam/common/.local/share/Steam`).

### Arch Linux / SteamOS / Arch-based distros

```bash
sudo pacman -S --needed python
git clone https://github.com/moersi58/fm27-database-plugin.git
cd fm27-database-plugin
python -m venv .venv
source .venv/bin/activate
pip install -e .

fm27-editor-mcp init
fm27-editor-mcp status
```

## Quickstart Example

Compile the included New Caledonia 2-tier example end to end:

```bash
python3 tools/pyramid_compiler.py compile examples/new_caledonia/pyramid.json -o /tmp/nc.xml
python3 tools/xml_to_fmf.py compile /tmp/nc.xml /tmp/A_test_New_Caledonia.fmf \
  --title "A_test_New_Caledonia" \
  --author "fm27-editor-mcp" \
  --verify "27.0.0"
```

## Connecting to AI Clients (MCP Setup)

The server speaks standard MCP JSON-RPC 2.0 over stdio with no external MCP SDK dependency. In every config below, replace `/path/to/fm27-editor-mcp/.venv/bin/fm27-editor-mcp` with your venv binary (on Windows: `C:\\path\\to\\fm27-editor-mcp\\.venv\\Scripts\\fm27-editor-mcp.exe`).

### Claude Desktop

Edit `claude_desktop_config.json`:
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "fm27-editor": {
      "command": "/path/to/fm27-editor-mcp/.venv/bin/fm27-editor-mcp"
    }
  }
}
```

Restart Claude Desktop, then ask Claude to run `env_status` or `db_lookup` to confirm the tools appear.

### Claude Code

```bash
claude mcp add fm27-editor -- /path/to/fm27-editor-mcp/.venv/bin/fm27-editor-mcp
```

### Cursor / Windsurf / VS Code / Cline

Add to `~/.cursor/mcp.json` (or `.vscode/mcp.json` in your workspace):

```json
{
  "mcpServers": {
    "fm27-editor": {
      "command": "/path/to/fm27-editor-mcp/.venv/bin/fm27-editor-mcp"
    }
  }
}
```

### ChatGPT & OpenAI Codex CLI

- **Codex CLI** (supports local stdio MCP directly): add to `~/.codex/config.toml`:

```toml
[mcp_servers.fm27-editor]
command = "/path/to/fm27-editor-mcp/.venv/bin/fm27-editor-mcp"
```

- **ChatGPT Desktop / Web (Developer Mode)**: ChatGPT connects to remote HTTP/SSE MCP endpoints rather than spawning local stdio commands directly. Expose the local server over Streamable HTTP/SSE using an MCP stdio bridge such as `supergateway` or `mcp-proxy`, then add the endpoint URL in ChatGPT Settings -> Connectors -> Developer Mode:

```bash
npx -y supergateway --stdio "/path/to/fm27-editor-mcp/.venv/bin/fm27-editor-mcp" --port 8765
```

### Grok (xAI)

The Grok web app does not natively spawn local stdio MCP servers. To drive this MCP with Grok models, configure your xAI API key in any stdio MCP host (such as **Cursor**, **Hermes Agent**, **OpenCode**, or **Cline**) and attach `fm27-editor` using the snippet for that host.

### Hermes Agent

Add to `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  fm27-editor:
    command: "/path/to/fm27-editor-mcp/.venv/bin/fm27-editor-mcp"
```

Optionally install the bundled skill so Hermes knows the authoring workflow automatically:

```bash
mkdir -p ~/.hermes/skills/fm27-editor
cp skills/fm27-editor/SKILL.md ~/.hermes/skills/fm27-editor/SKILL.md
```

## Path Auto-Detection & Environment Overrides

`fm27_editor_mcp/paths.py` auto-detects Steam libraries (via `libraryfolders.vdf`) and Sports Interactive user folders on **Windows**, **macOS**, and **Linux/Proton**. Generated caches and plan state live in your OS cache directory (`~/.cache/fm27-editor-mcp` on Linux, `~/Library/Caches/fm27-editor-mcp` on macOS, `%LOCALAPPDATA%\fm27-editor-mcp` on Windows), never inside the repo.

Override any path via environment variables:

| Variable | Purpose |
|---|---|
| `FM27_STEAM_DIR` | Steam install root |
| `FM27_GAME_DIR` | `Football Manager 27` install folder |
| `FM27_EDITOR_DIR` | `Football Manager 27 Editor` install folder |
| `FM27_EDITOR_EXE` | Path to `editor.exe` |
| `FM27_GAME_DATA_DIR` | FM27 `editor data` folder (where New Career loads `.fmf` files); setting it skips the question |
| `FM27_GAME_USER_DIR` | FM27 user folder (the one holding `editor data`); setting it skips the question |
| `FM27_EDITOR_DATA_DIR` | Editor 27 `editor data` folder |
| `FM27_GAME_LOG_DIR` | FM27 `Logs` folder (for `game_log_check`) |
| `FM27_DB_VERSIONS_DIR` | Base database versions folder (`.../shared/data/database/db`) |
| `FM27_BASE_DB_DIR` | Specific base DB folder (`.../2700/2700_fm`), skips the version choice; rerun `fm27-editor-mcp init` after switching |
| `FM27_CACHE_DIR` | Local cache directory for generated SQLite/JSON caches |
| `FM27_XML_BINARY_MAP` | Optional explicit path to a pre-built `xml_binary_map.json` |

## MCP Tools

| Category | Tools |
|---|---|
| Environment & sync | `game_folder`, `env_status`, `list_editor_data`, `sync_to_game`, `rebase_xml`, `compile_runbook` |
| Base DB lookup | `db_version`, `db_lookup` (supports `division_dbid` filter), `club_squad`, `db_free_ids`, `db_compile_changes`, `pack_preflight_country` |
| Database extensions | `db_build_fmf` (entity specs straight to `.fmf`), `person_fields` (columns of players, staff, officials, agents), `player_details` (current values of a player or staff member), `people_find` (by name, nationality and birthplace, heuristic), `media_find` (media and journalists of a `.fmf`), `game_log_check` |
| Schema | `schema_find`, `schema_node`, `schema_tree` |
| Declarative build & `.fmf` | `pyramid_compile` (with L2.5 checks), `compile_fmf`, `fmf_inspect` (cbd `rlgr`, `PLgn`, `meta_verf`, `fles_count`, `fles_comps`), `pack_preflight_packs`, `pack_merge`, `europe_bundle` |
| Surgical XML editing | `data_get`, `data_set`, `plan_verify`, `plan_apply`, `plan_revert`, `applied_plans` |
| Optional Editor CLI | `scenario_build`, `scenario_validate`, `set_test_mode`, `run_tests`, `read_editor_log` |

## Game user folder and caches

The game's user folder is not guessed silently. `list_editor_data`, `sync_to_game` and
`game_log_check` refuse until `game_folder` has been called with the user's answer. Suggestions come
from the game's own `user_data_location.xml`, the folder used last time and the default in Documents.

Local caches remember the size and date of the files they were built from and rebuild themselves
after a game update or a change of database version.

## Database extensions

`db_build_fmf` takes the same entity specs as `db_compile_changes` and writes a database-only `.fmf`
plus the XML next to it. Ways to reach common goals: `skills/fm27-editor/recipes.md`.

### Players and staff

Tables `player`, `staff` and `person`, mode `create` or `update`. An update names the person by
`dbid` plus `rdui` from `people_find`, which reads `people_db.dat`. A create needs `first_name`,
`second_name`, `date_of_birth` and `nation`; `dbid` is chosen from 2000000000 upwards. `player`
creates a player, `staff` a non-player, `person_type` `"player / non player"` both. Officials and
agents can be changed but not created.

Attributes are columns of the editor's schema (codes, editor labels or short names, see
`person_fields`), flat or under `attrs`; `positions` and `attributes` may group them. Only what is
given is written. The result carries `notes`, for example about usual values left to the game.

- `nation` is the column `Pnti`, which files made by the editor use for a person's nation.
  `nationality` is `Pnat`; whether the game reads it the same way is not verified.
- `weight` (kg, `Pwes`) is not in the editor's schema but written by published updates.
- List rows follow the shape found in real files for the lists named in `recipes.md`; other lists
  are written in a generic shape and reported in `notes`.
- A preferred move, a second nation, a squad number, the potential and attributes written by the
  plugin are identical to what the editor writes for the same change.
- `"mode": "delete"` with `dbid` and `rdui` removes a person, also one of the base database, with the
  same `DELE` entry the editor's Delete button writes. `people_find(delete=True, out_path=...)` writes
  such a list for a whole group (`nation_dbid`, `born_from`, `born_to`, `club_dbid`, birthplace).
- Not verified: loading created people in the game, and that the game honours removals.

### Media and journalists

Tables `media_source` and `journalist`, mode `create` or `update`. A create chooses its own ids
(`dbid` is optional). An existing entry is named by `dbid` plus `rdui`, which `media_find` reads from
a `.fmf`; media that exist only in the game's base database cannot be looked up.

| Table | Attributes |
|---|---|
| `media_source` | `name`, `url`, `types`, `period`, `scope`, `style`, `city`, `continent`, `nations`, `competitions`, `clubs`, `attends_press_conferences`, `is_fake` |
| `journalist` | `first_name`, `second_name`, `date_of_birth`, `gender`, `city_of_birth`, `nation`, `favourite_clubs`, `employer`, plus person and journalist columns (`Ppro`, `Jhon`, ...) |

`types`, `nations`, `competitions`, `clubs` and `favourite_clubs` add rows; nothing is removed.
`employer` is a media source created earlier in the same list, or `{"dbid": .., "rdui": ..}`. A
competition from another pack is given as `{"dbid": .., "uid": ..}`.

### Regional levels

A tier with `children` and a `top_playoff` is one competition with groups and a promotion play-off.
Without `top_playoff` but with promotion or relegation places, each child is a division of its own;
both numbers are tier totals and must divide by the number of children. A child may set `teams`,
`min_teams`, `max_teams` and any other tier setting.

### Merging packs

`pack_merge` writes one `.fmf` from several. Identical changes are kept once. It reports different
values for one field, two rows under one id and two rules files for the same competition or nation;
`on_conflict` `first` or `last` settles everything but id collisions. Rules for several nations in one
file are not verified in the game.

## Reading the base database

Only the base database of the game install is read, never editor data files or save games.

**Database version.** Version folders from `2700` upwards are listed by `db_version`. With more than
one installed, the database tools refuse to run until one is selected for the session; on the command
line set `FM27_BASE_DB_DIR`.

**What is read.** The binary formats are only partly known; a value that cannot be assigned safely is
left empty.

| Entity | Values | Source |
|---|---|---|
| Club | city | `client_db.dat` `table_3` |
| Club | team reputation (0-10000), stadium, division | `server_db.dat` `table_24` |
| Stadium | capacity, seating, expansion and used capacity | `server_db.dat` `table_21` |
| Competition | level (1 = top tier), reputation (0-10000) | `client_db.dat` `table_25` |
| Squad | players of each team of a club | `server_db.dat` `table_24` |
| Person | names, birth date, nationality, birth city, personality | `people_db.dat`, names from `client_db.dat` |
| Player | abilities, reputations, positions, attributes, height, body type | `people_db.dat` |
| Contract | club team, weekly wage, joined, signed, expiry, squad number | `people_db.dat`, teams from `server_db.dat` |

**Limits.** People are read by their primary nationality. A few records carry no readable id or no
unambiguous person index and are missing from results (`skipped_without_id`, `unresolved`). Whether a
squad entry is a loan or a permanent contract is not read. Reputation values are raw database values.
For staff, abilities, reputations, attributes, height and job preferences are read; tactics, coaching
style and tendencies are not. Contract clauses, preferred moves, injuries, history lists and club
finances are not read. The offsets were established by comparing single records with the editor's
screens and checked for plausibility across the database; contracts of loaned players are not
verified.

The people cache (`people_index.sqlite`) is built on the first `people_find`, `club_squad` or
`player_details` call (a few minutes) and
rebuilt when the database files change.

## Validation Layers (What Each Gate Certifies)

| Layer | Checks | Does NOT certify |
|---|---|---|
| **L1 (Schema)** | Every XML element ID, tag type, numeric range, enum value, and DB column code exists in FM27's own `format.fmf` / `editor.fmf` | That rules simulate cleanly in-game |
| **L2 (Referential)** | Referenced DBIDs exist in base DB; newly minted DBIDs sit strictly above SI's max `2000xxxxxx` range | Semantic league/cup consistency |
| **L2.5 (Semantic)** | Effective division team counts (`base - moved_out + moved_in + created == required`), cup team-source capacity, pro/rel symmetry, season/cup date windows, and gender alignment | Multi-season runtime edge cases |
| **L3 (Runtime)** | Optional: Editor 27 `Rules -> Test Rules / Test Competitions` or an in-game holiday season rollover | Balance or realism |

Standalone `compile_fmf(..., verify_version="27.0.0")` stamps `verf` metadata so FM27 enables the pack at New Career without locking it. Static L1 + L2 + L2.5 checks catch the common causes of rule disables (wrong team counts, under-supplied cups, date/pro-rel/gender mismatches), while complex multi-season rules should still be soak-tested in-game or in Editor 27.

## Standalone CLI Scripts

```bash
python3 scripts/list.py both
python3 scripts/rebase.py in.xml out.xml
python3 scripts/sync.py "MyMod.fmf"
python3 tools/fmf_codec.py inspect path/to/file.fmf
python3 tools/db_index.py verify
```

## Running Tests

```bash
python3 -m unittest discover -s tests
# or with pytest:
pytest
```

Offline unit tests run anywhere with no FM27 install required; live-database integration tests automatically skip when FM27 is not present.

## Architecture & Format Notes

- `docs/fmf_container_format.md`: `afe.` / `fmf.` v8 container, `details.aom` v4, and `cbd.` v6 TLV layout.
- `docs/scenario_schema.md`: Editor `.scn` JSON schema.
- `skills/fm27-editor/SKILL.md`: Agent skill guide for autonomous FM27 authoring.

## Disclaimer

`fm27-editor-mcp` is an independent, unofficial community tool and is not affiliated with, endorsed by, or sponsored by Sports Interactive or SEGA. It ships **zero** Football Manager game assets, databases, or binaries; all schemas and indexes are generated locally from your own legally owned copy of Football Manager 27. Editor-data `.fmf` archives store per-member encryption keys inline in plaintext by design; this tool only reads and writes user-authored editor data and does not bypass DRM.

## License

MIT (see `LICENSE`).
