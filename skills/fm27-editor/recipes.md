# Recipes: how to reach common goals

Ways to build things. None of them changes anything until the user asks for it. Look up every id
with `db_lookup` first and replace the `<...>` placeholders.

## Rename or edit a club, stadium, city or competition

`db_build_fmf` with one entity per record:

    {"table": "club", "mode": "update", "match": "<club>", "nation": "<nation>",
     "attrs": {"name": "<new name>", "short_name": "<short>", "nickname": "<nickname>"}}

For a stadium use `"table": "stadium"` with its `dbid` and `attrs` such as `name` or `capacity`.
`schema_find` lists further columns.

## Find a player or list a squad

`people_find(name="<words>")` matches every word, ignoring case and accents; add `nation_dbid` to
narrow it. `club_squad(club_dbid)` lists the players of a club's teams; `first_team` marks the club's
own team, and `unresolved` counts entries that could not be matched to a person.

## Change many people at once

`people_find` (nationality plus birth nation, birth cities or a lat/lon polygon) with `set_attrs`
and `out_path`, then `db_build_fmf(spec_path=...)`. Report the match count and that the scan can
miss people.

## Players and staff

`db_build_fmf` with `player` or `staff` entities. A create needs `first_name`, `second_name`,
`date_of_birth` and `nation`; ids are chosen for you:

    {"table": "player", "mode": "create", "attrs": {"first_name": "<first>", "second_name": "<second>",
     "date_of_birth": "<yyyy-mm-dd>", "nation": "<nation>", "club": <club dbid>,
     "contract_expires": "<yyyy-mm-dd>", "current_ability": <0-200>, "potential_ability": <0-200>},
     "positions": {"st": <1-20>, "amc": <1-20>}, "attributes": {"finishing": <1-20>}}
    {"table": "staff", "mode": "create", "attrs": {"first_name": "<first>", "second_name": "<second>",
     "date_of_birth": "<yyyy-mm-dd>", "nation": "<nation>", "club": <club dbid>, "job": <number>}}

To change someone, use `"mode": "update"` with `dbid` and `rdui` from `people_find`.
`player_details(dbid)` returns the current values of a player or staff member under names an update
accepts, for example to raise one attribute by two points. An attribute or position of 0 is not set
in the database; the game fills it.

- `person_fields(person_type, query)` lists every column with its range and allowed values.
- Positions: `gk dl dc dr wbl wbr dm ml mc mr aml amc amr st`. `Pace` means the attribute.
- Attributes that are left out are filled by the game. A negative value is one of the editor's random
  ranges; `potential_ability` -10 to -1 (and in between, like -85) likewise.
- Lists take rows: `second_nations`, `languages`, `playing_history`, `non_playing_history`,
  `achievements`, `favourite_clubs`, `favourite_people`, `disliked_people`, `injuries`,
  `award_bonuses`, `trained_in_nation`, `trained_at_club`, `days_at_club`, e.g.
  `"playing_history": [{"year": 2025, "club": <dbid>, "apps": 20, "goals": 3}]`.
  Rows are added; nothing is removed.
- Languages, injuries and awards are given by DBID; their names cannot be looked up.
- A person in a list is `{"dbid": .., "rdui": ..}` from `people_find`, or the name of one created
  earlier in the same list: `"disliked_people": [{"person": {...}, "level": 70}]`.
- A club created earlier in the same list can be named as the person's `club`.

## Remove people

One person: `{"table": "person", "mode": "delete", "dbid": .., "rdui": ..}` in `db_build_fmf`. A group:
`people_find(..., delete=True, out_path="remove.json")`, then `db_build_fmf(spec_path=...)`. Groups
are chosen with `nation_dbid`, `born_from`, `born_to`, `club_dbid` (players only) and the birthplace
filters, all combined with AND. Tell the user the count and get their go-ahead before building.
People without a readable id or birth date are not matched, so report `skipped_without_id`.

## Newspapers, broadcasters, fan media and journalists

`db_build_fmf` with `media_source` and `journalist` entities; a create needs no id:

    {"table": "media_source", "mode": "create", "attrs": {"name": "<name>", "types": ["newspaper"],
     "period": "weekly", "scope": "regional", "style": "broadsheet", "city": <city dbid>,
     "nations": [<nation dbid>], "clubs": [<club dbid>], "competitions": [<comp dbid>]}}
    {"table": "journalist", "mode": "create", "attrs": {"first_name": "<first>", "second_name": "<second>",
     "date_of_birth": "1984-05-02", "nation": <nation dbid>, "employer": "<name of the media source>"}}

Take names, places, clubs and how many entries from the user. `schema_find` shows the allowed values
of `types`, `period`, `scope` and `style`. To change an entry from an existing file, get `dbid` and
`rdui` with `media_find(fmf_path)` and use `"mode": "update"`.

## Combine several files

`pack_merge(inputs)` without `out_path` only reports. Show the user the conflicts and let them choose
which file wins before writing with `on_conflict`.

## A new league system for a nation

Write a `pyramid.json` (see `${CLAUDE_PLUGIN_ROOT}/examples/new_caledonia/`), then
`pyramid_compile` and `compile_fmf`. Ask the user for levels, team counts, promotion and
relegation, cups and season dates before writing it.

- Give every new competition a `three_letter_name` and colours (`fg_colour`, `bg_colour`,
  `trim_colour`). Without them the league screen in the game can fail.
- Regional groups: with `top_playoff` on the tier they form one competition and go up through the
  play-off; without it each group is a division of its own with direct promotion and relegation
  (`promotion_places` and `relegation_places` are tier totals, split evenly). Mixing both is not built.

## Move clubs into another nation

For each club set `nation`, `based_nation`, `continental_cup_nation` and `division`.

- Move reserve sides ("<club> II") too. They are separate records; `"division": "null"` takes
  them out of the old leagues.
- The leagues the clubs leave must keep their team count. Check with
  `db_lookup(entity_type="club", division_dbid=...)` and fill the gaps.

## Bring back a nation that no longer exists

New nations cannot be created. The base database holds unused extinct nation records that can be
filled with clubs, cities and a league system. Find it with `db_lookup(entity_type="nation")`,
set its continent, and set the national team coefficients (table `national_team`) if it should
have a European ranking.

## After the user has played the file

`game_log_check(fmf_path=...)` returns the game's competition errors and tells whether the game
folder holds the current file. Other `.fmf` files listed there may change the same records.
