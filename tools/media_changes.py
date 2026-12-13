#!/usr/bin/env python3
"""db_changes for media sources (table 7) and journalists (table 1).

Used by db_changes_compiler for entities with table "media_source" or "journalist".
The record shapes differ from the generic list records, so they are written here.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import quoteattr

import fmf_codec

MEDIA_TYPE_ID = 7
PERSON_TYPE_ID = 1
JOURNALIST_DCTY = 6  # written as flags, not as an integer
NEWSPAPER = 1  # the type a new row of the type list starts with
SYNTHETIC_DBID = (2_000_000_000, 2_099_000_000)

MEDIA_TABLES = ("media_source", "media", "mdso")
JOURNALIST_TABLES = ("journalist", "jour")

MEDIA_ALIASES = {
    "name": "Mnam", "url": "Murl", "types": "Mtyp", "period": "Mper", "scope": "Mscp",
    "style": "Msty", "city": "Mcyi", "continent": "Mcti", "nations": "Mnti", "competitions": "Mcmi",
    "clubs": "Mcli", "attends_press_conferences": "Mapc", "is_fake": "Misf",
}
JOURNALIST_ALIASES = {
    "first_name": "Pfna", "second_name": "Psna", "date_of_birth": "Pdob", "gender": "Pife",
    "city_of_birth": "Pcbi", "nation": "Pnti", "favourite_clubs": "Pfvc", "employer": "Jcem",
}
_RESERVED = {"table", "mode", "action", "dbid", "uid", "rdui", "attrs", "columns", "match"}


def _key(code: str) -> int:
    """A four-character code as the number the XML import expects."""
    return int.from_bytes(code.encode("ascii"), "big")


def _el(tag: str, eid: str, value, depth: int) -> str:
    return f'{chr(9) * depth}<{tag} id="{eid}" value={quoteattr(str(value))}/>'


def _null(eid: str, depth: int) -> str:
    return f'{chr(9) * depth}<null id="{eid}"/>'


def _rec(eid: str, code: str, children: list[str], depth: int) -> str:
    """A record that names itself by a four-character code."""
    tab = "\t" * depth
    body = [_el("unsigned", "id", _key(code), depth + 1), *children]
    return "\n".join([f'{tab}<record id="{eid}">', *body, f"{tab}</record>"])


class _Writer:
    def __init__(self, compiler, table_type: int, uid: int):
        self.compiler, self.table_type, self.uid = compiler, table_type, uid
        self.records: list[str] = []

    def change(self, prop: str, value_xml: str, old_xml: str = "", client: bool = False, language: bool = False):
        lines = [
            "\t\t<record>",
            _el("integer", "database_table_type", self.table_type, 3),
            _el("large", "db_unique_id", self.uid, 3),
            _el("unsigned", "property", _key(prop), 3),
            value_xml,
            _el("integer", "version", self.compiler.version, 3),
            _el("integer", "db_random_id", self.compiler.rng.randint(1, 2**31 - 1), 3),
        ]
        if old_xml:
            lines.append(old_xml)
        if client:
            lines.append(_el("boolean", "is_client_field", "true", 3))
        if language:
            lines.append(_el("boolean", "is_language_field", "true", 3))
        lines.append("\t\t</record>")
        self.records.append("\n".join(lines))

    def add_row(self, prop: str, value: str | None = None, client: bool = False):
        """Append a row to a list; `value` is the XML of the single element it holds."""
        children = [_el("integer", "lsop", 0, 4)]
        if value is not None:
            children.append(_rec("value", "valu", [value], 4))
        self.change(prop, _rec("new_value", "nwvl", children, 3), client=client)

    def set_column(self, prop: str, column: str, value_xml: str, defaults: list[str], client: bool = False):
        """Fill a column of the row just appended; `defaults` is what that row held before."""
        children = [value_xml, _el("integer", "lsop", 1, 4), _rec("olvl", "olvl", defaults, 4)]
        self.change(prop, _rec("new_value", column, children, 3), client=client)


def _date_old() -> str:
    """The date a new person holds before it is set."""
    return '\t\t\t<date id="old_value" day="1" month="1" year="1900" time="0"/>'


def _many(val) -> list:
    return val if isinstance(val, list) else [val]


def _enum(fmeta: dict, val) -> int:
    values, slugs = fmeta.get("enum_values") or {}, fmeta.get("enum_slugs") or {}
    text = str(val).strip()
    if text.isdigit() and text in values:
        return int(text)
    slug = "".join(c if c.isalnum() else "_" for c in text.lower()).strip("_")
    if slug in slugs:
        return int(slugs[slug])
    raise ValueError(f"{fmeta['field']} value {val!r} invalid; allowed: {sorted(slugs)}")


def _media_ref(compiler, ref) -> int:
    """Full uid of a media source: a dict with dbid and rdui/uid, or a name created earlier."""
    if isinstance(ref, dict):
        uid = ref.get("uid")
        if uid is None and ref.get("dbid") is not None and ref.get("rdui") is not None:
            uid = (int(ref["rdui"]) << 32) | int(ref["dbid"])
        if uid is not None:
            return int(uid)
    else:
        hit = compiler.batch_by_name.get(compiler._batch_key("media", str(ref), 0))
        if hit:
            return hit[1]
    raise ValueError(
        f"unknown media source {ref!r}: create it earlier in the same entity list, or pass "
        "{'dbid': .., 'rdui': ..} from media_find"
    )


def _identity(compiler, item: dict, mode: str, batch_key: tuple) -> tuple[int, int]:
    """(dbid, uid) of the entity; a create may leave the ids out."""
    dbid, uid, rdui = item.get("dbid"), item.get("uid"), item.get("rdui")
    if uid is None and dbid is not None and rdui is not None:
        uid = (int(rdui) << 32) | int(dbid)
    if mode == "update":
        if uid is not None:
            return int(uid) & 0xFFFFFFFF, int(uid)
        if dbid is None and batch_key in compiler.batch_by_name:
            return compiler.batch_by_name[batch_key]
        raise ValueError("update needs dbid plus rdui or uid (see media_find), or a name created earlier")
    if dbid is None:
        dbid = compiler.next_dbid_cursor.get("media_person") or compiler.rng.randint(*SYNTHETIC_DBID)
        compiler.next_dbid_cursor["media_person"] = dbid + 1
    if uid is None:
        uid = (compiler.rng.randint(1, 2**31 - 1) << 32) | int(dbid)
    return int(dbid), int(uid)


def _attributes(item: dict, aliases: dict) -> dict:
    """Friendly or four-character keys, flat or under attrs, to four-character codes."""
    raw = dict(item.get("attrs") or item.get("columns") or {})
    for k, v in item.items():
        if k not in _RESERVED and k not in raw:
            raw[k] = v
    return {aliases.get(k, k): v for k, v in raw.items() if v is not None and v != ""}


def compile_entity(compiler, item: dict) -> tuple[str, str, int, int, list[str]]:
    """One media_source or journalist spec -> (index type, label, dbid, uid, records)."""
    table = str(item.get("table") or item.get("type") or "").strip().lower()
    is_media = table in MEDIA_TABLES
    aliases = MEDIA_ALIASES if is_media else JOURNALIST_ALIASES
    mode = str(item.get("mode") or item.get("action") or "update").lower()
    if mode not in ("create", "update"):
        raise ValueError(f"invalid mode {mode!r}; expected 'create' or 'update'")
    if not item.get("table"):
        item = {k: v for k, v in item.items() if k != "type"}
    attrs = _attributes(item, aliases)

    fields = dict(compiler.schema["tables"].get("mdso" if is_media else "pers") or {})
    if not is_media:
        fields.update(compiler.schema["tables"].get("jour") or {})
    if not fields:
        raise ValueError("db_schema has no media/journalist table: rebuild the caches (fm27-editor-mcp init)")

    create = mode == "create"
    if is_media:
        index_type, label = "media", str(attrs.get("Mnam") or item.get("match") or item.get("dbid") or "")
    else:
        index_type = "person"
        label = " ".join(str(attrs[c]) for c in ("Pfna", "Psna") if c in attrs) or str(item.get("dbid") or "")
    if create:
        needed = ("Mnam",) if is_media else ("Pfna", "Psna", "Pdob")
        missing = [name for name, code in aliases.items() if code in needed and code not in attrs]
        if missing:
            raise ValueError(f"create {table} needs {', '.join(missing)}")

    batch_key = compiler._batch_key(index_type, label, 0)
    dbid, uid = _identity(compiler, item, mode, batch_key)
    writer = _Writer(compiler, MEDIA_TYPE_ID if is_media else PERSON_TYPE_ID, uid)
    if create:
        addr = compiler._emit_addr_create(writer.table_type, uid)
        if not is_media:
            addr = addr.replace('<integer id="dcty" value="0"/>', f'<unsigned id="dcty" value="{JOURNALIST_DCTY}"/>')
        # the editor names the nested record of a new row
        addr = addr.replace('<record id="new_value">\n', '<record id="new_value">\n' + _el("unsigned", "id", _key("nwvl"), 4) + "\n", 1)
        writer.records.append(addr)
        compiler.batch_by_dbid[(index_type, dbid)] = uid
    if label:
        compiler.batch_by_name[batch_key] = (dbid, uid)

    nation = attrs.get("Pnti")
    if nation is None and isinstance(attrs.get("Mnti"), (str, int)):
        nation = attrs["Mnti"]
    nation_dbid = compiler._resolve_entity("nation", nation)[0] if nation is not None else None

    def ref(kind, val):
        return compiler._resolve_entity(kind, val, nation_dbid=nation_dbid)

    def old(tag, value=None):
        if not create:
            return ""
        return _null("old_value", 3) if tag == "null" else _el(tag, "old_value", value, 3)

    def pointer(tag, value_el):
        return _rec("new_value", "nwvl", [_el(tag[0], tag[1], value_el, 4)], 3)

    def club_row(code, club, defaults):
        writer.add_row(code)
        cclu = _el("integer", "Cclu", ref("club", club)[0], 5)
        writer.set_column(code, "club", _rec("value", "valu", [cclu], 4), defaults)

    for code, val in attrs.items():
        meta = fields.get(code) or {}
        kind = meta.get("type")
        flags = {"client": bool(meta.get("is_client_field")),
                 "language": is_media and bool(meta.get("is_language_field"))}
        if code == "Murl" and is_media:  # written by the editor, not described by its schema
            writer.change(code, _el("string", "new_value", val, 3), old("string", ""), client=True)
        elif not meta:
            raise ValueError(f"unknown {table} attribute {code!r}; known: {sorted(aliases)}")
        elif code == "Mtyp":
            for entry in _many(val):
                number = _enum(meta["list_fields"]["Mtyp"], entry)
                writer.add_row(code, client=True)
                if number != NEWSPAPER:
                    writer.set_column(code, code, _el("integer", "value", number, 4),
                                      [_el("integer", "Mtyp", NEWSPAPER, 5)], client=True)
        elif code == "Mcli":
            for club in _many(val):
                club_row(code, club, [_null("club", 5), _el("string", "curl", "", 5)])
        elif code == "Pfvc":
            for club in _many(val):
                club_row(code, club, [_el("integer", "leve", 100, 5), _null("club", 5), _el("integer", "rrea", 1, 5)])
        elif code == "Mnti":
            for entry in _many(val):
                writer.add_row(code, _el("integer", "Nnat", ref("nation", entry)[0], 5), client=True)
        elif code == "Mcmi":
            for entry in _many(val):
                writer.add_row(code, _el("large", "comp", ref("comp", entry)[1], 5), client=True)
        elif code in ("Mcyi", "Pcbi"):
            writer.change(code, pointer(("integer", "city"), ref("city", val)[0]), old("null"), **flags)
        elif code == "Pnti":
            writer.change(code, pointer(("integer", "Nnat"), nation_dbid), old("null"), **flags)
        elif code == "Mcti":
            writer.change(code, pointer(("integer", "cont"), ref("continent", val)[0]), old("null"), **flags)
        elif code == "Jcem":
            writer.change(code, pointer(("large", "MedS"), _media_ref(compiler, val)), old("null"), **flags)
        elif code == "Pife":
            female = str(val).strip().lower() in ("female", "1", "true")
            if female or not create:
                writer.change(code, _el("boolean", "new_value", str(female).lower(), 3), old("boolean", "false"), **flags)
        elif kind == "enum":
            writer.change(code, _el("integer", "new_value", _enum(meta, val), 3), old("integer", 0), **flags)
        elif kind == "date":
            before = _date_old() if create else ""
            writer.change(code, compiler._render_value_xml(meta, val), before, **flags)
        elif kind in ("string", "boolean", "integer"):
            before = {"string": ("string", ""), "boolean": ("boolean", "false"), "integer": ("integer", 10)}.get(kind)
            writer.change(code, compiler._render_value_xml(meta, val), old(*before) if before else "", **flags)
        else:
            raise ValueError(f"{table} attribute {code!r} is not supported yet")
    return index_type, label, dbid, uid, writer.records


def media_in_fmf(path: Path) -> list[dict]:
    """Media sources and journalists a .fmf creates or renames, with the ids to refer to them."""
    _, data = fmf_codec.read_fmf(Path(path).read_bytes()).find_ext(".dbc")
    found: dict[tuple, dict] = {}
    names = {"Mnam": "name", "Pfna": "first_name", "Psna": "second_name"}
    for change in fmf_codec.parse_cbd(data).db_changes:
        prop, value = change.get("prty").value, change.get("nwvl").value
        if prop == "ADDR":
            table, dcty = value.get("dtty").value, value.get("dcty").value
            journalist = table == PERSON_TYPE_ID and dcty == chr(0) * 3 + chr(JOURNALIST_DCTY)
            if table != MEDIA_TYPE_ID and not journalist:
                continue
            key = tuple(value.get("duni").value)
            found[key] = {"kind": "journalist" if journalist else "media_source", "created": True,
                          "dbid": key[0], "rdui": key[1]}
        elif prop in names:
            key = tuple(change.get("duni").value)
            if key not in found:
                if change.get("dtty").value != MEDIA_TYPE_ID:
                    continue  # a renamed person is not necessarily a journalist
                found[key] = {"kind": "media_source", "created": False, "dbid": key[0], "rdui": key[1]}
            found[key][names[prop]] = value
    for entry in found.values():
        entry["uid"] = (entry["rdui"] << 32) | entry["dbid"]
        if entry["kind"] == "journalist":
            entry["name"] = " ".join(entry.get(k, "") for k in ("first_name", "second_name")).strip()
    return list(found.values())
