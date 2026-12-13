"""Find people in the FM27 base database (people_db.dat) by name, nationality and birthplace.

The record layout is only partly known. A record is recognised by its nationality
marker; the names and the birth date sit directly in front of it:

    [first name ref][surname ref][common name ref][str full name][u16 day][u16 year]
    [8 bytes]  03 02  [u32 nation index][u32 nation dbid] ... [u32 city index at +16]

A name ref is an index into client_db name_table_extra_0/1/2 plus a flag byte; the
first use of a name in the file is followed by the name itself. dbid and rdui are
found further back in the record by a heuristic. The record's person index there is
what the squad lists in server_db.dat refer to.

Player values and contracts are read by people_details.py. All people are read once
into a local SQLite cache; queries only read the cache.
"""
from __future__ import annotations

import datetime
import json
import re
import sqlite3
import struct
import unicodedata
from pathlib import Path

import db_index
import people_details
from fm27_editor_mcp import paths as _paths

_SCAN_AFTER = 2500
_SCAN_BEFORE = 700
_MAX_NAME = 200
_MAX_NAME_MATCHES = 5000
_NAME_KEYS = ("name", "first_name", "last_name", "common_name", "full_name")
_CACHE_VERSION = 5
_FOLD = str.maketrans({"đ": "d", "ø": "o", "ł": "l", "ß": "ss", "æ": "ae", "œ": "oe", "ı": "i", "þ": "th", "’": "'"})
# [u32 person index][u32 dbid][u32 rdui == dbid]
_IDENTITY = re.compile(rb"(..[\x00-\x0f]\x00)(....)\2", re.DOTALL)


def _member(base: Path, filename: str, block: str) -> bytes:
    raw = (base / filename).read_bytes()
    return db_index._read_member(raw, raw.find(db_index.ZSTD_MAGIC), db_index._read_toc(raw), block)


def _people_data(base: Path) -> bytes:
    raw = (base / "people_db.dat").read_bytes()
    return db_index.extract(raw[raw.find(db_index.ZSTD_MAGIC):])


def _name_table(base: Path, block: str) -> list[str]:
    data = _member(base, "client_db.dat", block)
    (count,) = struct.unpack_from("<I", data, 8)
    offset = 12
    names = []
    for _ in range(count):
        offset += 4
        name, offset = db_index._rd_str(data, offset)
        names.append(name)
    return names


def _name_tables(base: Path) -> tuple:
    """(first names, surnames, common names)."""
    return tuple(_name_table(base, f"name_table_extra_{number}") for number in range(3))


def _places(base: Path) -> tuple[list[dict], list[dict]]:
    lang = _paths.lang_db_path(base).name
    nations = db_index._parse_nations(_member(base, lang, "8_9"))
    cities = db_index._parse_cities(
        _member(base, lang, "8_2"), _member(base, "client_db.dat", "table_2"), nations)
    return nations, cities


def _starts(data: bytes, nations: list[dict], wanted: list[int]) -> list[int]:
    """Offsets of the nationality marker of every person with one of the `wanted` nation indexes."""
    markers = b"|".join(re.escape(struct.pack("<II", i, nations[i]["dbid"])) for i in wanted)
    return [m.start() + 2 for m in re.finditer(rb"\x03\x02(?:" + markers + rb")", data)]


def _string_before(data: bytes, end: int) -> tuple[int, str] | None:
    """(offset, text) of the length-prefixed string that ends at `end`."""
    for length in range(_MAX_NAME + 1):
        offset = end - length - 4
        if offset < 0:
            break
        if struct.unpack_from("<I", data, offset)[0] == length:
            try:
                return offset, data[offset + 4:end].decode("utf-8")
            except UnicodeDecodeError:
                continue
    return None


def _name_ref(data: bytes, end: int, table: list[str]) -> tuple[int, str] | None:
    """(offset, name) of the name reference that ends at `end`; name is "" when unset."""
    # first use of a name: [index][01][str name][index][12 bytes]
    (index,) = struct.unpack_from("<i", data, end - 16)
    if 0 <= index < len(table):
        name = table[index].encode("utf-8")
        head = struct.pack("<iBI", index, 1, len(name)) + name
        offset = end - 16 - len(head)
        if data[offset:offset + len(head)] == head:
            return offset, table[index]
    # later use: [index][00]
    (index,) = struct.unpack_from("<i", data, end - 5)
    if data[end - 1] != 0 or not -1 <= index < len(table):
        return None
    return end - 5, table[index] if index >= 0 else ""


def _birth_date(data: bytes, start: int) -> str | None:
    day, year = struct.unpack_from("<HH", data, start - 14)
    if not 1900 < year <= 2100 or not 1 <= day <= 366:
        return None
    return (datetime.date(year, 1, 1) + datetime.timedelta(days=day - 1)).isoformat()


def _names(data: bytes, start: int, tables: tuple) -> dict:
    """Names of the record whose nationality marker is at `start`; {} when they cannot be read."""
    full = _string_before(data, start - 14)
    if full is None:
        return {}
    end, full_name = full
    found = []
    for table in reversed(tables):
        ref = _name_ref(data, end, table)
        if ref is None:
            return {}
        end, name = ref
        found.append(name)
    common, last, first = found
    return {
        "name": common or f"{first} {last}".strip() or full_name,
        "first_name": first,
        "last_name": last,
        "common_name": common,
        "full_name": full_name,
    }


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower().translate(_FOLD))
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def _identity(data: bytes, start: int, end: int) -> tuple[int, int] | None:
    """(person index, dbid) of the record whose nationality marker is at `start`."""
    begin = start + 20
    before = data[max(0, begin - _SCAN_BEFORE):begin]
    stop = min(end, begin + _SCAN_AFTER)
    position = begin
    while match := _IDENTITY.search(data, position, stop):
        (index,) = struct.unpack("<I", match[1])
        (dbid,) = struct.unpack("<I", match[2])
        if index > 0 and dbid > 1000 and match[1] in before:
            return index, dbid
        position = match.start() + 1
    return None


def _source_identity(base: Path) -> str:
    files = {"cache": _CACHE_VERSION}
    for path in (base / "people_db.dat", base / "client_db.dat", _paths.lang_db_path(base)):
        stat = path.stat()
        files[path.name] = [str(path.resolve()), stat.st_size, stat.st_mtime_ns]
    return json.dumps(files, sort_keys=True)


def _squad_teams(base: Path) -> dict[int, set[int]]:
    """person index -> teams whose squad lists it; empty without server_db.dat."""
    if not (base / "server_db.dat").is_file():
        return {}
    conn = sqlite3.connect(db_index.build(db_dir=base).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        teams: dict[int, set[int]] = {}
        for team, person in conn.execute("SELECT team_dbid, person_index FROM squads"):
            teams.setdefault(person, set()).add(team)
        return teams
    finally:
        conn.close()


def _details(data: bytes, start: int, index: int, teams: set[int], full_name: str) -> tuple:
    contracts = people_details.contracts(data, start, index, teams) if teams else []
    return (people_details.player_block(data, start, index), people_details.personality(data, start),
            json.dumps(contracts) if contracts else None, people_details.staff_block(data, start, index),
            people_details.job_preferences(data, start, full_name))


def _rows(base: Path, nations: list[dict], cities: list[dict]):
    squads = _squad_teams(base)
    tables = _name_tables(base)
    data = _people_data(base)
    starts = _starts(data, nations, list(range(len(nations))))
    for number, start in enumerate(starts):
        identity = _identity(data, start, starts[number + 1] if number + 1 < len(starts) else len(data))
        names = _names(data, start, tables)
        (nation_index,) = struct.unpack_from("<I", data, start)
        (city_index,) = struct.unpack_from("<I", data, start + 16)
        city = cities[city_index] if city_index < len(cities) else None
        search = " | ".join((names.get("name", ""), f"{names.get('first_name', '')} {names.get('last_name', '')}",
                             names.get("full_name", "")))
        yield (
            identity[0] if identity else None,
            identity[1] if identity else None,
            *(names.get(key, "") for key in _NAME_KEYS),
            _birth_date(data, start),
            nations[nation_index]["dbid"],
            nations[nation_index]["name"],
            city["dbid"] if city else None,
            city["name"] if city else None,
            _fold(names.get("name", "")),
            _fold(search),
            *(_details(data, start, identity[0], squads.get(identity[0], set()),
                       names.get("full_name", ""))
              if identity else (None, None, None, None, None)),
        )


def build(*, db_dir: Path | None = None, out_path: Path | None = None) -> Path:
    """Create the people cache, or return it unchanged when it matches the database."""
    base = db_dir or _paths.base_db_dir()
    dest = out_path or _paths.cache_file("people_index.sqlite")
    source = _source_identity(base)
    if dest.exists():
        conn = sqlite3.connect(dest.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            if db_index._index_matches(conn, source):
                return dest
        finally:
            conn.close()

    nations, cities = _places(base)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".sqlite.tmp")
    tmp.unlink(missing_ok=True)
    conn = sqlite3.connect(str(tmp))
    try:
        conn.execute("CREATE TABLE index_source (identity TEXT NOT NULL)")
        conn.execute(f"CREATE TABLE people (person_index INTEGER, dbid INTEGER, {', '.join(_NAME_KEYS)}, "
                     "birth_date TEXT, nation_dbid INTEGER, nation TEXT, birth_city_dbid INTEGER, "
                     "birth_city TEXT, sort_name TEXT, search TEXT, block BLOB, personality BLOB, contracts TEXT, staff BLOB, jobs BLOB)")
        conn.executemany(f"INSERT INTO people VALUES ({','.join('?' * 19)})", _rows(base, nations, cities))
        conn.execute("CREATE INDEX idx_people_index ON people(person_index)")
        conn.execute("CREATE INDEX idx_people_nation ON people(nation_dbid)")
        conn.execute("INSERT INTO index_source VALUES (?)", (source,))
        conn.commit()
    finally:
        conn.close()
    tmp.replace(dest)
    return dest


def _query(index: Path, where: str, params: list) -> list[dict]:
    conn = sqlite3.connect(index.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in conn.execute(f"SELECT * FROM people WHERE {where}", params)]
    finally:
        conn.close()


def _person(row: dict) -> dict:
    person = {key: row[key] for key in (
        "dbid", *_NAME_KEYS, "birth_date", "nation_dbid", "nation", "birth_city_dbid", "birth_city")}
    person["rdui"] = row["dbid"]
    return person


def details(dbid: int, *, db_dir: Path | None = None, index_path: Path | None = None) -> dict | None:
    """One person with the player values and contracts the base database holds."""
    rows = _query(build(db_dir=db_dir, out_path=index_path), "dbid = ?", [int(dbid)])
    if not rows:
        return None
    row = rows[0]
    result = _person(row)
    result.update(people_details.decode(row["block"], row["personality"]))
    result["is_player"] = row["block"] is not None
    result["is_staff"] = row["staff"] is not None
    if row["block"] is None:
        result.update(people_details.decode_staff(row["staff"]))
    result.update(people_details.decode_jobs(row["jobs"]))
    result["contracts"] = json.loads(row["contracts"]) if row["contracts"] else []
    return result


def by_person_index(indexes: list[int], *, db_dir: Path | None = None,
                    index_path: Path | None = None) -> dict[int, dict]:
    """People for the person indexes of a squad list; ambiguous indexes are left out."""
    index = build(db_dir=db_dir, out_path=index_path)
    found: dict[int, list[dict]] = {}
    for offset in range(0, len(indexes), 500):
        chunk = indexes[offset:offset + 500]
        for row in _query(index, f"person_index IN ({','.join('?' * len(chunk))})", chunk):
            found.setdefault(row["person_index"], []).append(row)
    return {number: _person(rows[0]) for number, rows in found.items() if len(rows) == 1}


def _inside(lat: float, lon: float, polygon: list) -> bool:
    inside = False
    for (lat1, lon1), (lat2, lon2) in zip(polygon, polygon[1:] + polygon[:1]):
        if (lat1 > lat) != (lat2 > lat) and lon < lon1 + (lat - lat1) / (lat2 - lat1) * (lon2 - lon1):
            inside = not inside
    return inside


def find_people(
    nation_dbid: int | None = None,
    *,
    name: str = "",
    birth_nation_dbid: int | None = None,
    birth_city_dbids: list | None = None,
    polygon: list | None = None,
    born_from: str = "",
    born_to: str = "",
    club_dbid: int | None = None,
    db_dir: Path | None = None,
    index_path: Path | None = None,
) -> dict:
    """People by nationality, name, birth date and/or squad. All filters are combined with AND."""
    if nation_dbid is None and club_dbid is None and not (name or born_from or born_to):
        raise ValueError("pass nation_dbid, name, born_from, born_to or club_dbid")
    born_from, born_to = (datetime.date.fromisoformat(d).isoformat() if d else "" for d in (born_from, born_to))
    words = _fold(name).split()
    if name and not words:
        raise ValueError("name is empty")
    base = db_dir or _paths.base_db_dir()
    nations, cities = _places(base)
    if nation_dbid is not None and not any(n["dbid"] == nation_dbid for n in nations):
        raise ValueError(f"nation DBID {nation_dbid} not found")

    where = ["instr(search, ?) > 0"] * len(words)
    params: list = list(words)
    if nation_dbid is not None:
        where.append("nation_dbid = ?")
        params.append(nation_dbid)
    # ISO dates compare as text; people without a readable birth date never match
    if born_from:
        where.append("birth_date >= ?")
        params.append(born_from)
    if born_to:
        where.append("birth_date <= ?")
        params.append(born_to)
    index = build(db_dir=base, out_path=index_path)
    if club_dbid is not None:
        squad = by_person_index([person for _team, person in db_index.squad_rows(int(club_dbid))],
                                db_dir=base, index_path=index_path)
        if not squad:
            return {"people": [], "records_scanned": 0, "skipped_without_id": 0}
        where.append(f"person_index IN ({','.join('?' * len(squad))})")
        params.extend(squad)
    order = " ORDER BY (sort_name != ?), sort_name"
    params.append(" ".join(words))
    rows = _query(index, " AND ".join(where or ["1"]) + order, params)
    if name and len(rows) > _MAX_NAME_MATCHES:
        raise ValueError(f"more than {_MAX_NAME_MATCHES} people match {name!r}; add a nationality or a longer name")

    wanted_cities = set(birth_city_dbids or [])
    places = {city["dbid"]: city for city in cities}
    people: dict[int, dict] = {}
    skipped = 0
    for row in rows:
        city = places.get(row["birth_city_dbid"])
        if birth_nation_dbid is not None and (not city or city["nation_dbid"] != birth_nation_dbid):
            continue
        if wanted_cities and (not city or city["dbid"] not in wanted_cities):
            continue
        if polygon and (not city or not _inside(city["lat"], city["lon"], polygon)):
            continue
        if row["dbid"] is None:
            skipped += 1
            continue
        people[row["dbid"]] = _person(row)
    return {"people": list(people.values()), "records_scanned": len(rows), "skipped_without_id": skipped}
