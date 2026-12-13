#!/usr/bin/env python3
"""Merge several editor-data .fmf packs into one and report what collides.

Works on the binary records, so packs from any author can be merged. Identical
changes are kept once. A conflict is left to the caller: nothing is written until
it is told which side wins.
"""
from __future__ import annotations

import time
from pathlib import Path

import fmf_codec as fc

ADDR = "ADDR"
_IGNORED = {"rdui", "DBCI", "vers", "odvl"}  # differ between packs without changing the edit


def _plain(value):
    """A comparable, hashable form of a TLV value."""
    if isinstance(value, fc.TlvRecord):
        # some tools name a nested value "nwvl" and some do not; the edit is the same
        return tuple((f.tag, _plain(f.value)) for f in value.fields
                     if f.tag not in _IGNORED and not (f.tag == "id  " and f.value == "nwvl"))
    if isinstance(value, fc.TlvValue):
        return _plain(value.value)
    if isinstance(value, (list, tuple)):
        return tuple(_plain(v) for v in value)
    return value


def _val(rec: fc.TlvRecord, tag: str):
    field = rec.get(tag)
    return None if field is None else field.value


def _row_step(change: fc.TlvRecord) -> int | None:
    """lsop of a list change, None for a plain value."""
    value = _val(change, "nwvl")
    return _val(value, "lsop") if isinstance(value, fc.TlvRecord) else None


class _Pack:
    def __init__(self, path: Path):
        self.name = path.name
        archive = fc.read_fmf(path.read_bytes())
        dbc_path, data = archive.find_ext(".dbc")
        self.doc = fc.parse_cbd(data)
        self.extras = {p: blob for p, _, blob in archive.members if p != dbc_path and not p.endswith(".aom")}
        files = self.doc.meta.get("fles")
        self.files = list(files.value) if files and isinstance(files.value, list) else []


def _merge_changes(packs: list[_Pack], prefer: str, conflicts: list, counts: dict) -> list:
    kept: list = []  # changes in pack order; a dropped one becomes None
    rows: dict[tuple, dict] = {}  # (table, dbid) -> {uid: pack} of created rows
    scalars: dict[tuple, tuple] = {}  # key -> (value, pack, positions)
    list_rows: set = set()  # row operations of earlier packs

    for pack in packs:
        chunks: dict[tuple, list] = {}  # key -> row operations of this pack, each a list of positions
        own: dict[tuple, list] = {}  # key -> positions of this pack's writes to one value
        for change in pack.doc.db_changes:
            prop, value = _val(change, "prty"), _val(change, "nwvl")
            key = (_val(change, "dtty"), tuple(_val(change, "duni") or ()), prop)
            position = len(kept)
            kept.append(change)
            if prop == ADDR and isinstance(value, fc.TlvRecord):
                table, uid = _val(value, "dtty"), tuple(_val(value, "duni"))
                known = rows.setdefault((table, uid[0]), {})
                if known.get(uid, pack.name) != pack.name:
                    kept[position] = None
                    counts["identical_dropped"] += 1
                    continue
                other = next((name for name in known.values() if name != pack.name), None)
                if other:  # two different rows under one id: no side can simply win
                    conflicts.append({"kind": "id_collision", "table": table, "dbid": uid[0],
                                      "packs": [other, pack.name], "resolvable": False})
                known[uid] = pack.name
                continue
            step = _row_step(change)
            if step is not None:
                group = chunks.setdefault(key, [])
                if step != 1 or not group:
                    group.append([])
                group[-1].append(position)
                continue
            own.setdefault(key, []).append(position)

        # a pack may write a field twice, so only what it ends up with is compared
        for key, positions in own.items():
            content = _plain(_val(kept[positions[-1]], "nwvl"))
            seen = scalars.get(key)
            if seen is None:
                scalars[key] = (content, pack.name, positions)
                continue
            loser = positions
            if seen[0] == content:
                counts["identical_dropped"] += len(positions)
            else:
                conflicts.append({"kind": "value", "table": key[0], "dbid": key[1][0] if key[1] else None,
                                  "property": key[2], "values": [repr(seen[0])[:200], repr(content)[:200]],
                                  "packs": [seen[1], pack.name], "resolvable": True})
                if prefer == "last":
                    loser = seen[2]
                    scalars[key] = (content, pack.name, positions)
            for p in loser:
                kept[p] = None

        added = set()
        for key, group in chunks.items():
            for positions in group:
                row = (key, tuple(_plain(_val(kept[p], "nwvl")) for p in positions))
                if row in list_rows:
                    for p in positions:
                        kept[p] = None
                    counts["identical_dropped"] += len(positions)
                added.add(row)
        list_rows |= added
    return [c for c in kept if c is not None]


def _file_scope(record: fc.TlvRecord):
    """What a rules file governs; None if it names no nation and no competition."""
    comp, nation = _val(record, "comp"), _val(record, "nati")
    if isinstance(comp, fc.TlvRecord):
        dbid = _val(comp, "DBID")
        comp = dbid if dbid is not None else _plain(comp)
    if comp is None and nation is None:
        return None
    return (_val(record, "ftye"), _plain(comp), _plain(nation), bool(_val(record, "PLgn")),
            _val(record, "Bran") or 0)


def _merge_files(packs: list[_Pack], prefer: str, conflicts: list, counts: dict) -> list:
    kept: list = []
    scopes: dict = {}  # scope -> (content, pack, position)
    unscoped: set = set()
    for pack in packs:
        for item in pack.files:
            record = item.value
            content, scope = _plain(record), _file_scope(record)
            if scope is None:
                if content in unscoped:
                    counts["identical_dropped"] += 1
                    continue
                unscoped.add(content)
                kept.append(item)
                continue
            seen = scopes.get(scope)
            if seen is None or seen[1] == pack.name:
                scopes[scope] = (content, pack.name, len(kept))
                kept.append(item)
            elif seen[0] == content:
                counts["identical_dropped"] += 1
            else:
                conflicts.append({"kind": "rules_file", "file_type": scope[0], "competition": scope[1],
                                  "nation": scope[2], "packs": [seen[1], pack.name], "resolvable": True})
                if prefer == "last":
                    kept[seen[2]] = item
                    scopes[scope] = (content, pack.name, seen[2])
    return kept


def merge(paths: list[Path], on_conflict: str = "report") -> tuple[dict, fc.CbdDocument | None, dict]:
    """-> (report, merged document or None if a conflict blocks it, extra archive members)."""
    if on_conflict not in ("report", "first", "last"):
        raise ValueError("on_conflict must be report, first or last")
    if len(paths) < 2:
        raise ValueError("merge needs at least two .fmf files")
    packs = [_Pack(p) for p in paths]
    if len({p.name for p in packs}) != len(packs):
        raise ValueError("the input files need different names, the report refers to them by name")

    conflicts: list = []
    warnings: list = []
    counts = {"identical_dropped": 0}
    changes = _merge_changes(packs, on_conflict, conflicts, counts)
    files = _merge_files(packs, on_conflict, conflicts, counts)

    extras: dict = {}
    for pack in packs:
        for path, blob in pack.extras.items():
            if path in extras and extras[path][0] != blob:
                conflicts.append({"kind": "member", "path": path, "packs": [extras[path][1], pack.name],
                                  "resolvable": True})
                if on_conflict != "last":
                    continue
            extras[path] = (blob, pack.name)

    nations = {_plain(_val(p.doc.header, "rlgr")) for p in packs if _val(p.doc.header, "rlgr") is not None}
    blocked = any(not c["resolvable"] for c in conflicts) or (on_conflict == "report" and bool(conflicts))
    report = {"ok": not blocked, "packs": [p.name for p in packs], "conflicts": conflicts, "warnings": warnings,
              "db_changes": len(changes), "rule_files": len(files), **counts}
    if blocked:
        return report, None, {}

    base = next((p for p in packs if p.files), packs[0])
    header, meta = base.doc.header, base.doc.meta
    if files:
        meta.set_field("fles", fc.WT_LIST, files)
    header.set_field("dchc", fc.WT_UINT64, len(changes))
    if len(nations) > 1:
        # one header names one nation; a file for several carries none
        header.fields = [f for f in header.fields if f.tag not in ("rlgr", "PLgn")]
        warnings.append("rules for several nations in one file: that the game loads this is not verified, "
                        "keep the single packs as a fallback")
    elif nations and header.get("rlgr") is None:
        source = next(p.doc.header for p in packs if p.doc.header.get("rlgr") is not None)
        header.fields += [f for f in source.fields if f.tag in ("rlgr", "PLgn")]
    merged = fc.CbdDocument(header=header, meta=meta, db_changes=changes)
    return report, merged, {path: blob for path, (blob, _) in extras.items()}


def write(doc: fc.CbdDocument, extras: dict, out: Path, title: str, description: str, author: str) -> None:
    now = int(time.time())
    details = fc.DetailsAom(version=4, handler="LEAGUE_DATA_UPDATE_TYPE_HANDLER", title=title,
                            description=description, author=author, steam_id=None,
                            raw_tail=fc.AOM_NO_PLATFORM_TAIL).serialize()
    blobs = {f"{out.stem}.dbc": fc.serialize_cbd(doc), "_data/details.aom": details, **extras}
    members = []
    for path, blob in blobs.items():
        name = Path(path)
        members.append((path, fc.TocFile(name.stem, name.suffix, 0, 0, len(blob), now, now), blob))
    archive = fc.FmfArchive(magic=fc.AFE_MAGIC, version=8, comp_flag=0, root_name=out.stem,
                            members=members, toc_tree=fc.TocDir(out.stem))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(fc.write_fmf(archive))
    fc.parse_cbd(fc.read_fmf(out.read_bytes()).find_ext(".dbc")[1])  # fail loudly on an unreadable result
