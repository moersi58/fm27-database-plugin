---
name: fm27-editor
description: Use when authoring, validating, or compiling FM27 editor data (.fmf) through the fm27-editor MCP.
version: 2.0.0
author: fm27-editor-mcp
license: MIT
metadata:
  hermes:
    tags: [football-manager, fm27, editor, xml, fmf, mcp]
---

# Authoring FM27 Editor Data

The `fm27-editor` MCP handles the entire authoring, validation, and compilation loop headlessly, including compiling XML directly into loadable `.fmf` (`afe.` v8) archives without launching Editor 27.

## First-Time Setup

Before the first build on a machine, follow the `setup` skill (without the plugin:
`fm27-editor-mcp init`, then `fm27-editor-mcp status`).

All generated caches (`db_index.sqlite`, `schema_cache.json`, `db_schema.json`, `xml_binary_map.json`) live in the user cache directory (`paths.cache_dir()`), never inside the repository.

For what the user wants to achieve (rename, new league, moving clubs, reviving a nation, bulk
changes), read [recipes.md](recipes.md) first.

## Where the Game Folder Is (ask every session)

Call `game_folder` at the start of every session, before anything that builds, copies or checks
files for the game. When `ask_user` is true, always ask the user which folder to use (the question
tool if the client has one, otherwise a numbered list): the candidates with the recommended one
first, and the option to type another path. Then call `game_folder(use=<path>)`. Never pick for the
user, even if there is only one candidate. An `out_path` for the game goes into the returned
`editor_data` folder.

## Which Database Version

Call `db_version` before the first database task of a session. When `ask_user` is true, propose the
listed versions to the user as a selectable choice (the question tool if the client has one,
otherwise a numbered list), newest first and marked as recommended, then call
`db_version(use=<version>)`. Never pick for the user. The choice lasts for the session. Only the
installed base database is read; editor data files (`.fmf`) and save games are not.

## Reading the Base Database

    db_lookup("club", "<name>")             city, stadium, team reputation (0-10000), division
    db_lookup("stadium", "<name>")          city, capacity, seating, expansion and used capacity
    db_lookup("comp", "<name>")             level (1 = top tier, empty for cups), reputation (0-10000)
    club_squad(club_dbid)                   players in the club's teams, with names and birth dates
    people_find(name="<words>")             people by name, optionally with nation_dbid
    player_details(dbid)                    abilities, positions, attributes, personality, contract

Empty values mean the tool could not read them safely; do not guess them. The first `club_squad` or
`people_find` call builds a local people cache and takes a few minutes. These reputation numbers are
the raw database values; check the column's range with `schema_find` before writing one back.

## Autonomous Authoring Loop (Declarative Pyramids)

    env_status                                      check paths and environment
    db_lookup(entity_type="nation"|"comp"|"club")   inspect real DBIDs AND base-DB club divisions
    db_lookup(entity_type="club", division_dbid=X)  list EVERY club currently in division X in base DB
    db_free_ids(entity_type="club"|"comp", count=N) allocate collision-free 2000xxxxxx DBIDs once per build
    pyramid_compile(config_path, output_path)       compile XML + run L1 schema & L2.5 semantic checks
    compile_fmf(xml_path, out_path, verify_version="27.0.0")  compile directly to loadable .fmf
    fmf_inspect(path)                               verify archive members, dchc, and verf stamps
    sync_to_game(filename, overwrite=True)          copy .fmf to FM27's editor data folder

Always check `db_lookup(entity_type="club", division_dbid=...)` before editing an existing base-DB division. Any untouched base-DB club left in that division still counts toward FM27's required team count (`pyramid_compile` enforces this automatically via its L2.5 semantic check and fails closed on mismatches).

## Database Extensions (no new league system)

For changes to clubs, stadiums, cities, competitions, nations or people:

    db_lookup(...)                         find the real records; never invent an id
    db_free_ids(entity_type, count)        only for new records
    db_build_fmf(out_path, entities=[...]) entity specs straight to a loadable .fmf
    sync_to_game(...)                      or give an out_path in the game's editor data folder
    game_log_check(fmf_path=...)           after the user has tested the file in FM27

Entity spec: `{"table": "club", "mode": "update", "match": "<name>", "nation": "<nation>", "attrs": {...}}`
(see [recipes.md](recipes.md)). Tables: nation, national_team, city, stadium, club, comp,
local_region, player, staff, person, media_source, journalist. `schema_find` shows the columns of a
table, `person_fields` those of a person.

Changes to many people (for example a new nationality by birthplace):

    people_find(nation_dbid, birth_nation_dbid | birth_city_dbids | polygon,
                set_attrs={"nationality": <dbid>}, out_path="people.json")
    db_build_fmf(out_path, spec_path="people.json")

`people_find` relies on a partly known record layout. Tell the user the match count and that
people can be missing.

Players and staff can be created and changed (see [recipes.md](recipes.md)). Only what you pass is
written, so take every value from the user or ask; pass on the `notes` of the result. Read a
player's current values with `player_details` before changing them relative to what they are.

Do not start tests or checks on your own; the user decides when to load the file in the game.

## Surgical Edits on Existing XML

When modifying an existing XML file rather than compiling from `pyramid.json`:

    schema_find / schema_node      verify the exact field id or enum token before editing
    data_get                       inspect current values
    data_set                       propose a hash-locked plan (writes nothing)
    plan_verify gates=[1]          grade schema faults introduced by the plan
    plan_apply                     apply atomically with pre-image backup (or plan_revert)
    compile_fmf                    compile updated XML to .fmf

## The Two Namespaces That Look Alike

Field IDs and enum values are both lowercase tokens:
- `number_rounds` is a **field**: goes in `id=`.
- `set_team_placing`, `max_years_for_playing_contract` are **enum values**: go in `value=` or `enum=`.

`schema_find` tags every hit `field` or `enum_value`. Always check the tag, because writing an enum token as `id=` is silently ignored by FM27.

## Validation Gates & Honest Boundaries

| Gate | Certifies | Does NOT certify |
|---|---|---|
| L1 (Schema) | XML element IDs, tag types, ranges, enums, and DB column codes match FM27's `format.fmf` / `editor.fmf` | Runtime rule behavior |
| L2 (Referential) | Base-DB foreign keys exist; newly minted IDs do not collide with SI's range | Semantic league/cup consistency |
| L2.5 (Semantic) | Effective division team counts (`base - moved_out + moved_in + created == required`), cup team-source capacity, pro/rel symmetry, date windows, gender match | Multi-season engine edge cases |
| L3 (Runtime) | Optional: Editor 27 `Test Rules / Test Competitions` or in-game holiday season rollover | Balance or realism |

`compile_fmf(..., verify_version="27.0.0")` produces unlocked `.fmf` files that load directly in FM27 New Career. For complex multi-tier or multi-cup pyramids, recommend an in-game holiday rollover test to confirm L3 runtime stability.
