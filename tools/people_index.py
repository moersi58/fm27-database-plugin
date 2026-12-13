"""Find people in the FM27 base database (people_db.dat) by nationality and birthplace.

The record layout is only partly known, so this is a heuristic scan: a record is
recognised by its nationality marker, and people whose ids cannot be located in
the record are counted and skipped.
"""
from __future__ import annotations

import re
import struct
from pathlib import Path

import db_index
from fm27_editor_mcp import paths as _paths

_SCAN_AFTER = 2500
_SCAN_BEFORE = 700


def _member(base: Path, filename: str, block: str) -> bytes:
    raw = (base / filename).read_bytes()
    return db_index._read_member(raw, raw.find(db_index.ZSTD_MAGIC), db_index._read_toc(raw), block)


def _inside(lat: float, lon: float, polygon: list) -> bool:
    inside = False
    for (lat1, lon1), (lat2, lon2) in zip(polygon, polygon[1:] + polygon[:1]):
        if (lat1 > lat) != (lat2 > lat) and lon < lon1 + (lat - lat1) / (lat2 - lat1) * (lon2 - lon1):
            inside = not inside
    return inside


def _identity(data: bytes, start: int, end: int) -> tuple[int, int] | None:
    """(dbid, rdui) of the record whose birth city field ends at `start`."""
    window = data[start:min(end, start + _SCAN_AFTER)]
    before = data[max(0, start - _SCAN_BEFORE):start]
    for offset in range(len(window) - 12):
        index, dbid, rdui = struct.unpack_from("<III", window, offset)
        if dbid == rdui and dbid > 1000 and 0 < index < 800000 and struct.pack("<I", index) in before:
            return dbid, rdui
    return None


def find_people(
    nation_dbid: int,
    *,
    birth_nation_dbid: int | None = None,
    birth_city_dbids: list | None = None,
    polygon: list | None = None,
    db_dir: Path | None = None,
) -> dict:
    """People with nationality `nation_dbid`. Birthplace filters are combined with AND."""
    base = db_dir or _paths.base_db_dir()
    nations = db_index._parse_nations(_member(base, "lang_db.dat", "8_9"))
    cities = db_index._parse_cities(
        _member(base, "lang_db.dat", "8_2"), _member(base, "client_db.dat", "table_2"), nations)
    nation_index = next((i for i, n in enumerate(nations) if n["dbid"] == nation_dbid), None)
    if nation_index is None:
        raise ValueError(f"nation DBID {nation_dbid} not found")
    wanted_cities = set(birth_city_dbids or [])

    raw = (base / "people_db.dat").read_bytes()
    data = db_index.extract(raw[raw.find(db_index.ZSTD_MAGIC):])
    marker = struct.pack("<II", nation_index, nation_dbid)
    starts = [m.start() for m in re.finditer(re.escape(marker), data) if data[m.start() - 1] == 2]

    people: dict[int, dict] = {}
    skipped = 0
    for number, start in enumerate(starts):
        (city_index,) = struct.unpack_from("<I", data, start + 16)
        city = cities[city_index] if city_index < len(cities) else None
        if birth_nation_dbid is not None and (not city or city["nation_dbid"] != birth_nation_dbid):
            continue
        if wanted_cities and (not city or city["dbid"] not in wanted_cities):
            continue
        if polygon and (not city or not _inside(city["lat"], city["lon"], polygon)):
            continue
        end = starts[number + 1] if number + 1 < len(starts) else len(data)
        identity = _identity(data, start + 20, end)
        if identity is None:
            skipped += 1
            continue
        dbid, rdui = identity
        people[dbid] = {
            "dbid": dbid,
            "rdui": rdui,
            "birth_city_dbid": city["dbid"] if city else None,
            "birth_city": city["name"] if city else None,
        }
    return {"people": list(people.values()), "records_scanned": len(starts), "skipped_without_id": skipped}
