#!/usr/bin/env python3
"""db_changes for people (table 1): players, staff and everyone else with a person record.

Used by db_changes_compiler for entities with table "person", "player" or "staff",
mode create, update or delete.
The field codes come from the editor's schema, the record shapes from .fmf files that
create people. Only what the caller gives is written; the game fills the rest.
"""
from __future__ import annotations

import db_schema

PERSON_TYPE_ID = 1
SYNTHETIC_DBID = (2_000_000_000, 2_099_000_000)
PEOPLE_TABLES = ("person", "pers", "player", "staff")

NON_PLAYER, PLAYER, BOTH, OFFICIAL, AGENT = 1, 2, 3, 4, 18
TABLE_TYPES = {"player": PLAYER, "staff": NON_PLAYER}
# Schema tables that hold the columns of each person type.
TYPE_TABLES = {
    PLAYER: ("pers", "play"),
    NON_PLAYER: ("pers", "nnpl"),
    BOTH: ("pers", "play", "nnpl"),
    OFFICIAL: ("pers", "offc"),
    AGENT: ("pers", "agen"),
}
ALL_TABLES = ("pers", "play", "nnpl", "offc", "agen")
# Written by published updates but missing from the editor's schema. Weight is in kg
# (identified by its values next to the height of the same people).
EXTRA_FIELDS = {"Pwes": {"field": "Pwes", "type": "integer", "label": "Weight", "min": 20, "max": 200,
                         "property": db_schema.pack_property("Pwes")}}
# The record type a new person starts as, as seen in real files. Others cannot be created.
CREATE_DCTY = {PLAYER: 2, BOTH: 2, NON_PLAYER: 1}

POSITIONS = {
    "gk": "Pgoa", "dl": "Pdls", "dc": "Pdce", "dr": "Pdrs", "wbl": "Pwbl", "wbr": "Pwbr",
    "dm": "Pdmc", "ml": "Pmls", "mc": "Pmce", "mr": "Pmrs", "aml": "Paml", "amc": "Pamc",
    "amr": "Pamr", "st": "Pace",
}
ALIASES = {
    "first_name": "Pfna", "second_name": "Psna", "surname": "Psna", "last_name": "Psna",
    "common_name": "Pcna", "full_name": "Pfln", "date_of_birth": "Pdob", "birth_date": "Pdob",
    "gender": "Pife", "person_type": "Ptyp", "nation": "Pnti", "nationality": "Pnat",
    "second_nations": "PNRs", "city_of_birth": "Pcbi", "height": "Phes", "weight": "Pwes", "hair_colour": "Phcl",
    "hair_length": "Phln", "skin_tone": "Pskt", "ethnicity": "Peth", "club": "Pcti", "job": "PCJO",
    "secondary_job": "PSJO", "date_joined": "Pcjd", "contract_signed": "Pcsd",
    "contract_expires": "Pcex", "contract_type": "Pces", "contract_status": "Pcst", "wage": "Pcwg",
    "squad_number": "Psnu", "squad_status": "PMsq", "international_apps": "Piap",
    "international_goals": "Pigl", "u21_apps": "Puia", "u21_goals": "Puig", "languages": "PElg",
    "days_at_club": "Pdcn", "playing_history": "Plhs", "non_playing_history": "Pnph",
    "achievements": "Pacl", "favourite_clubs": "Pfvc", "trained_in_nation": "Phgn",
    "trained_at_club": "Phgc", "agent": "Pagt", "favourite_people": "Pfvp",
    "disliked_people": "Pdsp", "injuries": "Pijl", "award_bonuses": "Pabl",
}
_PLAYER_ALIASES = {
    **POSITIONS,
    "current_ability": "PCAB", "potential_ability": "PPAB", "current_reputation": "PCRP",
    "home_reputation": "PHRP", "world_reputation": "PWRP", "left_foot": "PDlf", "right_foot": "PDri",
    "off_the_ball": "PDmv", "teamwork": "PDtm", "aerial_reach": "PDae", "punching": "PDtp",
    "rushing_out": "PDro",
}
_STAFF_ALIASES = {
    "current_ability": "Ncra", "potential_ability": "Npta", "current_reputation": "Ncrr",
    "home_reputation": "Nhmr", "world_reputation": "Nwrr",
}
TYPE_ALIASES = {PLAYER: _PLAYER_ALIASES, NON_PLAYER: _STAFF_ALIASES}

_NO_DATE = {"day": 1, "month": 1, "year": 1900}
# List columns in the order the editor writes them, each with the value a new row holds.
# None = empty; ("flags", n) = stored as flags in the row state.
LIST_ROWS: dict[str, dict] = {
    "PElg": {"lang": None, "prof": 10, "csln": False, "proe": 2},
    "Pdcn": {"Ttea": None, "days": 1, "0t21": False, "d152": False, "bfat": False, "etto": False,
             "0t19": False, "d021": False},
    "Pnph": {"team": None, "join": _NO_DATE, "left": _NO_DATE, "tjob": ("flags", 11)},
    "Plhs": {"year": 1900, "yror": 0, "clid": None, "onln": False, "trib": False, "ytht": False,
             "apps": ("flags", 0), "gols": ("flags", 0), "cash": None, "divi": None, "info": None,
             "hsfl": 0, "join": _NO_DATE, "leav": _NO_DATE},
    "PNRs": {"ntin": 80, "nati": None},
    "Pfvc": {"leve": 100, "club": None, "rrea": 1},
    "Phgn": {"nati": None, "hgty": 1},
    "Phgc": {"club": None, "hgty": 1},
    "Pacl": {"team": None, "comp": None, "plac": 1, "date": None, "year": None, "ajob": None,
             "prom": False, "otea": None, "wgps": False},
    "Pfvp": {"leve": 100, "pers": None, "perm": False, "rrea": 1},
    "Pdsp": {"leve": 100, "pers": None, "perm": False},
    "Pijl": {"inju": None, "stdt": _NO_DATE, "endt": _NO_DATE, "futu": False, "perm": False, "seve": 0,
             "pret": False, "side": None},
    "Pabl": {"abaw": None, "abch": 0},
}
# Columns the editor writes as text in a new value and as a number in the row state.
_TEXT_VALUES = {("Pijl", "side")}
COLUMN_ALIASES = {
    "PElg": {"language": "lang", "proficiency": "prof"},
    "Pdcn": {"club": "Ttea", "nation": "Ttea"},
    "Pnph": {"club": "team", "from": "join", "to": "left", "job": "tjob"},
    "Plhs": {"club": "clid", "competition": "divi", "from": "join", "to": "leav", "goals": "gols",
             "loan": "onln", "youth": "ytht", "fee": "cash", "order": "yror"},
    "PNRs": {"nation": "nati", "info": "ntin"},
    "Pfvc": {"level": "leve", "reason": "rrea"},
    "Phgn": {"nation": "nati", "type": "hgty"},
    "Phgc": {"type": "hgty"},
    "Pacl": {"club": "team", "competition": "comp", "type": "plac", "job": "ajob",
             "opposition": "otea"},
    "Pfvp": {"person": "pers", "level": "leve", "reason": "rrea", "permanent": "perm"},
    "Pdsp": {"person": "pers", "level": "leve", "permanent": "perm"},
    "Pijl": {"injury": "inju", "start": "stdt", "end": "endt", "future": "futu", "permanent": "perm",
             "severity": "seve"},
    "Pabl": {"award": "abaw", "amount": "abch"},
}
# Tag of the pointer inside a list row, by target table.
_ROW_POINTERS = {"team": "Ttea", "club": "Cclu", "nation": "Nnat", "language": "lang",
                 "competition": "comp", "person": "Pers", "injury": "injr", "award": "awrd"}
_HIDDEN_TYPES = ("button", "label", "colour")
_RESERVED = {"table", "type", "mode", "action", "match", "dbid", "uid", "rdui", "attrs",
             "columns", "positions", "attributes"}


def _slug(text: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in str(text).lower()).strip("_")


def _is_display_copy(table: str, code: str, meta: dict) -> bool:
    """play also lists every attribute a second time (Pacc, ...); files store the PD.. ones."""
    return table == "play" and meta.get("type") == "attribute" and not code.startswith("PD")


def fields_for(schema: dict, person_type: int | None) -> dict[str, tuple[str, dict]]:
    """code -> (schema table, field) of everything a person of this type can hold."""
    out: dict[str, tuple[str, dict]] = {}
    for table in TYPE_TABLES.get(person_type, ALL_TABLES):
        for code, meta in (schema["tables"].get(table) or {}).items():
            if _is_display_copy(table, code, meta) or meta.get("type") in _HIDDEN_TYPES:
                continue
            out.setdefault(code, (table, meta))
    for code, meta in EXTRA_FIELDS.items():
        out.setdefault(code, ("pers", meta))
    return out


def resolve_field(fields: dict, person_type: int | None, key: str) -> str:
    """Four-character code of a code, alias or editor label."""
    slug = _slug(key)
    matches = [c for c, (_, meta) in fields.items()
               if _slug(meta.get("label", "")) == slug and not meta.get("is_read_only")]
    if key in fields:
        # "Pace" is the striker's code and the label of the pace attribute: the label wins
        return matches[0] if key == "Pace" and len(matches) == 1 else key
    code = ALIASES.get(slug) or TYPE_ALIASES.get(person_type, {}).get(slug)
    if code in fields:
        return code
    if len(matches) == 1:
        return matches[0]
    if not matches:
        matches = sorted({a[slug] for a in TYPE_ALIASES.values() if a.get(slug) in fields})
    if matches:
        listed = ", ".join(f"{c} ({fields[c][1].get('label')}, {fields[c][0]})" for c in matches)
        raise ValueError(f"person field {key!r} is ambiguous here, use the code: {listed}; "
                         "or say table 'player' or 'staff'")
    raise ValueError(f"unknown person field {key!r}; see person_fields")


def _person_type(compiler, item: dict, attrs: dict) -> int | None:
    table = str(item.get("table") or item.get("type") or "").strip().lower()
    given = None
    for key in ("Ptyp", "person_type"):
        if key in attrs:
            given = attrs.pop(key)
    if given is None:
        return TABLE_TYPES.get(table)
    meta = compiler.schema["tables"]["pers"]["Ptyp"]
    slugs = meta.get("enum_slugs") or {}
    text = str(given).strip()
    number = int(text) if text.isdigit() else slugs.get(_slug(text))
    if number is None or str(number) not in (meta.get("enum_values") or {}):
        raise ValueError(f"person_type {given!r} invalid; allowed: {sorted(slugs)}")
    attrs["Ptyp"] = number
    return number


def _identity(compiler, item: dict, mode: str, label: str) -> tuple[int, int]:
    """(dbid, uid). A create may leave the ids out."""
    dbid, uid, rdui = item.get("dbid"), item.get("uid"), item.get("rdui")
    if uid is None and dbid is not None and rdui is not None:
        uid = (int(rdui) << 32) | int(dbid)
    if mode == "update":
        if uid is not None:
            return int(uid) & 0xFFFFFFFF, int(uid)
        if dbid is None:
            hit = compiler.batch_by_name.get(compiler._batch_key("person", label, 0))
            if hit:
                return hit
        raise ValueError("person update needs dbid plus rdui or uid (see people_find), "
                         "or the name of a person created earlier in this list")
    if dbid is None:
        dbid = compiler.next_dbid_cursor.get("person") or compiler.rng.randint(*SYNTHETIC_DBID)
        compiler.next_dbid_cursor["person"] = int(dbid) + 1
    if uid is None:
        uid = (compiler.rng.randint(1, 2**31 - 1) << 32) | int(dbid)
    return int(dbid), int(uid)


def _collect_attrs(item: dict) -> dict:
    raw = dict(item.get("attrs") or item.get("columns") or {})
    for key, value in item.items():
        if key not in _RESERVED and key not in raw:
            raw[key] = value
    for group in ("positions", "attributes"):
        raw.update(item.get(group) or {})
        raw.update(raw.pop(group, None) or {})
    return {k: v for k, v in raw.items()
            if v is not None and not (isinstance(v, str) and not v.strip())}


def _person_pointer(meta: dict, value) -> str:
    """A pointer to another person, given as dict with dbid and rdui or uid."""
    if not isinstance(value, dict) or value.get("dbid") is None:
        raise ValueError(f"{meta['field']} needs {{'dbid': .., 'rdui': ..}} (see people_find)")
    uid = value.get("uid") or ((int(value["rdui"]) << 32) | int(value["dbid"]))
    return (f'\t\t\t<record id="new_value">\n\t\t\t\t<large id="Pers" value="{uid}"/>\n'
            f'\t\t\t\t<integer id="DBID" value="{int(value["dbid"])}"/>\n\t\t\t</record>')


def _record(compiler, uid: int, meta: dict, value_xml: str) -> str:
    lines = [
        "\t\t<record>",
        f'\t\t\t<integer id="database_table_type" value="{PERSON_TYPE_ID}"/>',
        f'\t\t\t<large id="db_unique_id" value="{uid}"/>',
        f'\t\t\t<unsigned id="property" value="{meta["property"]}"/>',
        value_xml,
        f'\t\t\t<integer id="version" value="{compiler.version}"/>',
        f'\t\t\t<integer id="db_random_id" value="{compiler.rng.randint(1, 2**31 - 1)}"/>',
    ]
    if meta.get("is_client_field"):
        lines.append('\t\t\t<boolean id="is_client_field" value="true"/>')
    lines.append("\t\t</record>")
    return "\n".join(lines)


def _key(code: str) -> int:
    return int.from_bytes(code.encode("ascii"), "big")


class _Rows:
    """Writes the rows of one list property the way the editor does."""

    def __init__(self, compiler, uid: int, meta: dict):
        self.compiler, self.uid, self.meta = compiler, uid, meta
        self.code = meta["field"]
        self.columns = meta.get("list_fields") or {}

    def _value(self, column: str, value, tag: str, depth: int, in_state: bool) -> str:
        """XML of one column, as a new value (tag "value") or as part of the row state."""
        tab = "\t" * depth
        cmeta = self.columns.get(column) or {}
        default = LIST_ROWS[self.code][column]
        if value is None:
            return f'{tab}<null id="{tag}"/>'
        if not cmeta and isinstance(default, bool):
            return f'{tab}<boolean id="{tag}" value="{str(bool(value)).lower()}"/>'
        if isinstance(default, tuple):
            number = value[1] if isinstance(value, tuple) else self._number(cmeta, value)
            element = "unsigned" if in_state else "integer"
            return f'{tab}<{element} id="{tag}" value="{number}"/>'
        if cmeta.get("type") == "database_record_unique_id":
            return self._pointer(cmeta, value, tag, depth, in_state)
        if (self.code, column) in _TEXT_VALUES and not in_state:
            return f'{tab}<string id="{tag}" value="{self._number(cmeta, value)}"/>'
        if not cmeta or cmeta.get("type") in ("enum", "multiple_enum"):
            return f'{tab}<integer id="{tag}" value="{self._number(cmeta, value)}"/>'
        return self.compiler._render_value_xml(cmeta, value, tag_name=tag, indent=tab)

    def _number(self, cmeta: dict, value) -> int:
        text = str(value).strip()
        if text.lstrip("-").isdigit():
            return int(text)
        slugs = cmeta.get("enum_slugs") or {}
        if _slug(text) in slugs:
            return int(slugs[_slug(text)])
        raise ValueError(f"{self.code}.{cmeta.get('field')} value {value!r} invalid; "
                         f"allowed: {sorted(slugs) or 'numbers'}")

    def _pointer(self, cmeta: dict, value, tag: str, depth: int, in_state: bool) -> str:
        import db_changes_compiler

        target = cmeta.get("target_table")
        pointer = _ROW_POINTERS.get(target)
        if not pointer:
            raise ValueError(f"{self.code}.{cmeta['field']}: unsupported target {target!r}")
        if target == "person":
            dbid, uid = self._person(value)
        elif target in ("injury", "award"):
            # not in db_index: the editor's id, repeated in both halves of the uid
            dbid = self._number({}, value)
            uid = (dbid << 32) | dbid
        else:
            index_type = db_changes_compiler.FK_TARGET[target][0]
            dbid, uid = self.compiler._resolve_entity(index_type, value)
        tab = "\t" * depth
        lines = [f'{tab}<record id="{tag}">',
                 f'{tab}\t<unsigned id="id" value="{_key(cmeta["field"] if in_state else "valu")}"/>',
                 f'{tab}\t<large id="{pointer}" value="{uid}"/>']
        if not in_state:
            lines.append(f'{tab}\t<integer id="DBID" value="{dbid}"/>')
        lines.append(f"{tab}</record>")
        return "\n".join(lines)

    def _person(self, value) -> tuple[int, int]:
        """(dbid, uid) of another person: a dict, a name created earlier, or a base database DBID."""
        if isinstance(value, dict) and value.get("dbid") is not None:
            dbid = int(value["dbid"])
            return dbid, int(value.get("uid") or ((int(value.get("rdui") or dbid) << 32) | dbid))
        text = str(value).strip()
        if text.isdigit() and int(text) < SYNTHETIC_DBID[0]:
            # base database people repeat the DBID as their random id
            return int(text), (int(text) << 32) | int(text)
        hit = self.compiler.batch_by_name.get(self.compiler._batch_key("person", text, 0))
        if hit:
            return hit
        raise ValueError(f"person {value!r}: give {{'dbid': .., 'rdui': ..}} (see people_find) or the "
                         "name of a person created earlier in this list")

    def _change(self, body: list[str]) -> str:
        value = "\n".join(['\t\t\t<record id="new_value">', *body, "\t\t\t</record>"])
        return _record(self.compiler, self.uid, {**self.meta, "is_client_field": False}, value)

    def row(self, item: dict) -> list[str]:
        if not isinstance(item, dict):
            raise ValueError(f"{self.code} rows are objects with these columns: {list(LIST_ROWS[self.code])}")
        aliases = COLUMN_ALIASES.get(self.code, {})
        labels = {_slug(m.get("label", "")): c for c, m in self.columns.items()}
        given = {}
        for key, value in item.items():
            column = key if key in LIST_ROWS[self.code] else aliases.get(_slug(key)) or labels.get(_slug(key))
            if column not in LIST_ROWS[self.code]:
                raise ValueError(f"unknown column {key!r} on {self.code}; known: {list(LIST_ROWS[self.code])}")
            if value is not None and value != "":
                given[column] = value
        out = [self._change(['\t\t\t\t<integer id="lsop" value="0"/>'])]
        state = dict(LIST_ROWS[self.code])
        for column, default in LIST_ROWS[self.code].items():
            if column not in given:
                continue
            body = [f'\t\t\t\t<unsigned id="id" value="{_key(column)}"/>',
                    self._value(column, given[column], "value", 4, in_state=False),
                    '\t\t\t\t<integer id="lsop" value="1"/>',
                    '\t\t\t\t<record id="olvl">',
                    f'\t\t\t\t\t<unsigned id="id" value="{_key("olvl")}"/>']
            body += [self._value(c, v, c, 5, in_state=True) for c, v in state.items()]
            body.append("\t\t\t\t</record>")
            out.append(self._change(body))
            value = given[column]
            state[column] = ("flags", self._number(self.columns.get(column) or {}, value)) \
                if isinstance(default, tuple) else value
        return out


def _value_records(compiler, uid: int, meta: dict, value) -> tuple[list[str], str | None]:
    """Records for one field, plus a note when the list shape is not confirmed by a real file."""
    kind = meta.get("type")
    if meta.get("is_read_only"):
        raise ValueError(f"field {meta['field']} ({meta.get('label')}) is read-only")
    if kind == "list":
        rows = value if isinstance(value, list) else [value]
        if meta["field"] in LIST_ROWS:
            writer = _Rows(compiler, uid, meta)
            return [r for item in rows for r in writer.row(item)], None
        note = f"list {meta['field']} ({meta.get('label')}) has no confirmed row shape; check it in game"
        return compiler._emit_list_records(PERSON_TYPE_ID, uid, meta, rows), note
    if kind == "database_record_unique_id" and meta.get("target_table") == "person":
        return [_record(compiler, uid, meta, _person_pointer(meta, value))], None
    return [compiler._emit_field_change(PERSON_TYPE_ID, uid, meta, value)], None


def _create_record(compiler, uid: int, person_type: int) -> str:
    addr = compiler._emit_addr_create(PERSON_TYPE_ID, uid)
    addr = addr.replace('<integer id="dcty" value="0"/>',
                        f'<unsigned id="dcty" value="{CREATE_DCTY[person_type]}"/>')
    return addr.replace('<record id="new_value">\n',
                        f'<record id="new_value">\n\t\t\t\t<unsigned id="id" value="{_key("nwvl")}"/>\n', 1)


def _missing_usual(person_type: int, codes: set) -> list[str]:
    """What people created by the editor usually carry and this one does not."""
    usual = {"club": "Pcti", "contract_expires": "Pcex"}
    if person_type in (PLAYER, BOTH):
        usual |= {"current_ability": "PCAB", "potential_ability": "PPAB"}
        if not codes & set(POSITIONS.values()):
            usual["positions"] = "Pace"
    if person_type in (NON_PLAYER, BOTH):
        usual |= {"job": "PCJO"}
    return [name for name, code in usual.items() if code not in codes]


def _delete(compiler, item: dict) -> tuple[str, int, int, list[str]]:
    """Removes a person, written the way the editor writes its Delete button."""
    extra = sorted(_collect_attrs(item))
    if extra:
        raise ValueError(f"delete takes only dbid and rdui, not: {', '.join(extra)}")
    if item.get("dbid") is None or (item.get("rdui") is None and item.get("uid") is None):
        raise ValueError("person delete needs dbid plus rdui or uid (see people_find)")
    dbid, uid = _identity(compiler, item, "update", "")
    meta = {"property": db_schema.pack_property("DELE"), "is_client_field": True}
    record = _record(compiler, uid, meta, '\t\t\t<boolean id="new_value" value="true"/>')
    return str(dbid), dbid, uid, [record]


def compile_entity(compiler, item: dict) -> tuple[str, int, int, list[str]]:
    """One person spec -> (label, dbid, uid, records). Notes go to compiler.notes."""
    table = str(item.get("table") or item.get("type") or "").strip().lower()
    mode = str(item.get("mode") or item.get("action") or "update").lower()
    if mode == "delete":
        return _delete(compiler, item)
    if mode not in ("create", "update"):
        raise ValueError(f"invalid mode {mode!r}; expected 'create', 'update' or 'delete'")
    if not compiler.schema["tables"].get("pers"):
        raise ValueError("db_schema has no person table: rebuild the caches (fm27-editor-mcp init)")
    attrs = _collect_attrs(item)
    person_type = _person_type(compiler, item, attrs)
    fields = fields_for(compiler.schema, person_type)

    values: dict[str, object] = {}
    for key, value in attrs.items():
        code = resolve_field(fields, person_type, key)
        if code in values:
            raise ValueError(f"field {code} is given twice (again as {key!r})")
        values[code] = value

    create = mode == "create"
    label = " ".join(str(values[c]) for c in ("Pfna", "Psna") if c in values) \
        or str(values.get("Pcna") or item.get("match") or item.get("dbid") or "")
    if create:
        if person_type not in CREATE_DCTY:
            raise ValueError("create needs table 'player' or 'staff' (or person_type player, non player "
                             "or player / non player); other person types cannot be created yet")
        needed = {"first_name": "Pfna", "second_name": "Psna", "date_of_birth": "Pdob", "nation": "Pnti"}
        missing = [name for name, code in needed.items() if code not in values]
        if missing:
            raise ValueError(f"create {table} needs {', '.join(missing)}")
        values["Ptyp"] = person_type

    dbid, uid = _identity(compiler, item, mode, label)
    records: list[str] = []
    if create:
        records.append(_create_record(compiler, uid, person_type))
        compiler.batch_by_dbid[("person", dbid)] = uid
    if label:
        compiler.batch_by_name[compiler._batch_key("person", label, 0)] = (dbid, uid)

    for code, value in values.items():
        new, note = _value_records(compiler, uid, fields[code][1], value)
        records.extend(new)
        if note:
            compiler.notes.append(f"{label}: {note}")
    if "Pnat" in values:
        compiler.notes.append(f"{label}: wrote 'nationality' (Pnat). Files made by the editor store a "
                              "person's nation in 'nation' (Pnti); check the result in game.")
    if create:
        missing = _missing_usual(person_type, set(values))
        if missing:
            compiler.notes.append(f"{label}: not given, the game decides: {', '.join(missing)}")
    return label, dbid, uid, records


def describe(schema: dict, person_type: str = "player", query: str = "") -> dict:
    """What a person of this type can hold: codes with labels, or details of the matches."""
    meta = schema["tables"]["pers"]["Ptyp"]
    slugs = meta.get("enum_slugs") or {}
    number = TABLE_TYPES.get(person_type) or slugs.get(_slug(person_type))
    if number not in TYPE_TABLES:
        raise ValueError(f"unknown person type {person_type!r}; use player, staff, official, agent "
                         "or player / non player")
    fields = fields_for(schema, number)
    fields = {c: (t, m) for c, (t, m) in fields.items() if not m.get("is_read_only")}
    names: dict[str, list[str]] = {}
    for alias, code in {**ALIASES, **TYPE_ALIASES.get(number, {})}.items():
        names.setdefault(code, []).append(alias)
    result = {"person_type": person_type, "field_count": len(fields),
              "create_needs": ["first_name", "second_name", "date_of_birth", "nation"]
              if number in CREATE_DCTY else "cannot be created, only updated"}
    words = _slug(query)
    if not words:
        result["fields"] = {c: m.get("label", "") for c, (_, m) in fields.items()}
        result["hint"] = "pass query (code, label or alias) for types, ranges, values and list columns"
        return result
    matches, exact = [], []
    for code, (table, m) in fields.items():
        keys = [_slug(code), _slug(m.get("label", "")), *names.get(code, [])]
        if not any(words in key for key in keys):
            continue
        entry = {"code": code, "label": m.get("label"), "table": table, "type": m.get("type")}
        for key in ("min", "max", "target_table"):
            if key in m:
                entry[key] = m[key]
        if code in names:
            entry["aliases"] = names[code]
        if m.get("enum_slugs"):
            entry["values"] = m["enum_slugs"]
        if m.get("list_fields"):
            entry["columns"] = {c: col.get("label") for c, col in m["list_fields"].items()}
            entry["row_shape_confirmed"] = code in LIST_ROWS
        (exact if words in keys else matches).append(entry)
    matches = exact + matches
    result["matches"] = matches[:60]
    result["matched"] = len(matches)
    return result
