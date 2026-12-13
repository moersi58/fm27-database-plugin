#!/usr/bin/env python3
"""Player values, staff values and club contract inside a people_db.dat record.

The offsets were found by comparing one record with the values the FM27 Editor shows
for that player. Both parts start with the record's person index:

    player part   [u32 index][u8 type][u16 home, current, world reputation][u16 ability]
                  [i16 potential] ... +35 15 positions, +50 54 attributes, +132 [u16 height]
                  +134 [u8 body type]
    contract      -43 [date expiry] -24 [date signed] -17 [u8 squad number]
                  0 [u32 index][u32 ?][u32 team dbid][u32 weekly wage]

    staff part    [u32 index][u8 type 1][u16 n] n*7 bytes, then from there on: [u16 home, current,
                  world reputation][u16 ability][i16 potential] ... +20 52 attributes
                  ... +110 [u8 height]

    job part      job preferences (0-20), 19 bytes of which the first 15 are used, behind a byte 1, a fixed 68 bytes
                  before the full name ([u32 length][utf-8]) that precedes the birth date

The eight personality values follow the nationality of the person. A 0 means the
value is not set in the database and the game fills it.
"""
from __future__ import annotations

import datetime
import struct

_BEFORE = 1500
BLOCK_SIZE = 132
# The editor's order; the database also keeps a sweeper value it no longer shows.
POSITIONS = ("gk", None, "dl", "dc", "dr", "dm", "ml", "mc", "mr", "aml", "amc", "amr", "st",
             "wbl", "wbr")
ATTRIBUTES = (
    "PDcr", "PDdr", "PDfn", "PDhd", "PDls", "PDmr", "PDmv", "PDps", "PDpn", "PDtk", "PDvs",
    "PDhn", "PDae", "PDca", "PDcm", "PDkc", "PDth", "PDan", "PDdc", "PDoo", "PDpt", "PDrf",
    "PDft", "PDtc", "PDlf", "PDri", "PDfl", "PDcs", "PDtm", "PDwr", "PDlt", "PDec", "PDro",
    "PDtp", "PDac", "PDfk", "PDst", "PDsm", "PDpc", "PDjm", "PDld", "PDdt", "PDbl", "PDbr",
    "PDcy", "PDag", "PDal", "PDim", "PDij", "PDvt", "PDnf", "PDde", "PDcp", "PDcc")
PERSONALITY = ("Pada", "Pamb", "Ploy", "Ppre", "Ppro", "Pspo", "Ptem", "Pcvy")
# The editor's list "all attributes", in its order; None is a slot without a verified code.
STAFF_ATTRIBUTES = (
    "NDat", "NDbs", None, "NDdi", "NDld", None, "NDin", None, None, "NDpt", "NDpr", "NDrs",
    "NDwy", "NDde", "NDbp", "NDmg", None, None, None, "NDdp", None, "NDfx", "NDht", "NDsr",
    "NDto", "NDwd", None, "NDgs", "NDja", "NDjp", "NDmm", "NDmo", "NDph", "NDtk", "NDca",
    "NDdf", "NDfi", "NDmn", "NDth", "NDtc", "NDda", None, None, "NDvr", "NDjd", None, None,
    "NDim", "NDec", "NNeg", "NDjs", "NDsp")
_STAFF_SIZE = 111
# Stored order of the job preferences (the editor shows them in another one).
JOB_PREFERENCES = ("PPmn", "PPam", "PPco", "PPph", "PPsc", "PPgk", "PPfc", "PPch", "PPdf", "PPhy",
                   "PPpd", "PPtd", "PPda", "PPss", "PPpc")
BODY_TYPES = {1: "ectomorph", 2: "ecto-mesomorph", 3: "mesomorph", 4: "meso-endomorph",
              5: "endomorph"}
_NO_DATE_YEAR = 1900
_JOIN_BEFORE = b"\x01\x00\x6c\x07"  # the empty date in front of the joined date
_JOIN_AFTER = b"\x00\x00\xff\xff\xff\xff"


def _occurrences(data: bytes, start: int, index: int):
    """Positions of the person index in front of the nationality of the record at `start`."""
    key = struct.pack("<I", index)
    position = data.find(key, max(0, start - _BEFORE), start)
    while position >= 0:
        yield position
        position = data.find(key, position + 1, start)


def _date(data: bytes, offset: int) -> str | None:
    day, year = struct.unpack_from("<HH", data, offset)
    if not _NO_DATE_YEAR < year <= 2100 or not 1 <= day <= 366:
        return None
    return (datetime.date(year, 1, 1) + datetime.timedelta(days=day - 1)).isoformat()


def player_block(data: bytes, start: int, index: int) -> bytes | None:
    """The player part of the record from its type byte on, or None for non-players."""
    for position in _occurrences(data, start, index):
        block = data[position + 4:position + 4 + BLOCK_SIZE]
        if len(block) < BLOCK_SIZE or block[0] not in (2, 3):
            continue
        home, current, world, ability, potential = struct.unpack_from("<4Hh", block, 1)
        if (max(home, current, world, ability) <= 200 and -100 <= potential <= 200
                and max(block[31:100]) <= 20):
            return block
    return None


def staff_block(data: bytes, start: int, index: int) -> bytes | None:
    """The staff part of the record from its reputation on, or None for people without one."""
    for position in _occurrences(data, start, index):
        if data[position + 4] != 1:
            continue
        (entries,) = struct.unpack_from("<H", data, position + 5)
        first = position + 7 + 7 * entries
        block = data[first:first + _STAFF_SIZE]
        if entries > 64 or len(block) < _STAFF_SIZE or first + _STAFF_SIZE > start:
            continue
        home, current, world, ability, potential = struct.unpack_from("<4Hh", block, 0)
        if (max(home, current, world, ability) <= 200 and -100 <= potential <= 200
                and max(block[20:20 + len(STAFF_ATTRIBUTES)]) <= 20):
            return block
    return None


def decode_staff(block: bytes | None) -> dict:
    """Stored bytes to values keyed like a db_build_fmf staff entity."""
    if not block:
        return {}
    home, current, world, ability, potential = struct.unpack_from("<4Hh", block, 0)
    height = block[110]
    return {
        "current_ability": ability,
        "potential_ability": potential,
        "current_reputation": current,
        "home_reputation": home,
        "world_reputation": world,
        "height": height if 100 <= height <= 230 else None,
        "attributes": {code: value for code, value in zip(STAFF_ATTRIBUTES, block[20:72]) if code},
    }


def job_preferences(data: bytes, start: int, full_name: str) -> bytes | None:
    """The stored job preferences; `full_name` as the record holds it, empty if it has none."""
    length = len(full_name.encode("utf-8"))
    name_at = start - 18 - length  # the birth date is 14 bytes before the nationality
    first = name_at - 68
    if first < 1 or struct.unpack_from("<I", data, name_at)[0] != length or data[first - 1] != 1:
        return None
    values = data[first:first + len(JOB_PREFERENCES)]
    return values if max(values) <= 20 else None


def decode_jobs(values: bytes | None) -> dict:
    if not values:
        return {}
    return {"job_preferences": dict(zip(JOB_PREFERENCES, values))}


def personality(data: bytes, start: int) -> bytes | None:
    """The eight personality values; `start` is the record's nationality marker."""
    values = data[start + 8:start + 16]
    return values if len(values) == 8 and max(values) <= 20 else None


def contracts(data: bytes, start: int, index: int, teams: set[int]) -> list[dict]:
    """Club contracts of the record: one per team in `teams` the person index is stored with."""
    found = []
    for position in _occurrences(data, start, index):
        if position < 43:
            continue
        team, wage = struct.unpack_from("<II", data, position + 8)
        if team not in teams:
            continue
        joined = None
        low = max(0, start - _BEFORE)
        marker = data.rfind(_JOIN_BEFORE, low, position)
        while marker >= 0 and joined is None:
            if data[marker + 8:marker + 14] == _JOIN_AFTER:
                joined = _date(data, marker + 4)
            marker = data.rfind(_JOIN_BEFORE, low, marker)
        number = data[position - 17]
        found.append({
            "team_dbid": team,
            "wage": wage,
            "date_joined": joined,
            "contract_signed": _date(data, position - 24),
            "contract_expires": _date(data, position - 43),
            "squad_number": number if 0 < number < 100 else None,
        })
    return found


def decode(block: bytes | None, traits: bytes | None) -> dict:
    """Stored bytes to values keyed like a db_build_fmf player entity."""
    result: dict = {}
    if traits:
        result["personality"] = dict(zip(PERSONALITY, traits))
    if not block:
        return result
    home, current, world, ability, potential = struct.unpack_from("<4Hh", block, 1)
    (height,) = struct.unpack_from("<H", block, 128)
    result.update({
        "current_ability": ability,
        "potential_ability": potential,
        "current_reputation": current,
        "home_reputation": home,
        "world_reputation": world,
        "height": height if 100 <= height <= 230 else None,
        "body_type": BODY_TYPES.get(block[130]),
        "positions": {name: value for name, value in zip(POSITIONS, block[31:46]) if name},
        "attributes": dict(zip(ATTRIBUTES, block[46:100])),
    })
    return result
