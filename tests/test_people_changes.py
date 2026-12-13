"""Tests for tools/people_changes.py (players and staff)."""
from __future__ import annotations

import random
import struct
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import db_changes_compiler as dcc  # noqa: E402
import fmf_codec  # noqa: E402
import people_changes  # noqa: E402
import xml_to_fmf  # noqa: E402
from fm27_editor_mcp import paths, registry  # noqa: E402

PLAYER = {"table": "player", "mode": "create", "attrs": {
    "first_name": "Sam", "second_name": "Reed", "date_of_birth": "2008-03-04", "nation": 20,
    "club": 30, "weight": 74}, "positions": {"st": 20, "amc": 15},
    "attributes": {"acceleration": 15, "Off The Ball": -3}}
STAFF = {"table": "staff", "mode": "create", "attrs": {
    "first_name": "Ann", "second_name": "Lee", "date_of_birth": "1980-01-01", "nation": 20,
    "determination": 12, "current_ability": 110,
    "non_playing_history": [{"club": 30, "from": "2020-07-01", "job": 5}]}}


@unittest.skipUnless(paths.editor_fmf_path().is_file(), "FM27 editor.fmf not installed")
class TestPeopleChanges(unittest.TestCase):
    def _compiler(self):
        compiler = dcc.DbChangesCompiler(rng=random.Random(5))
        # references are plain ids here: no base database needed
        compiler._resolve_entity = lambda kind, val, **kw: (int(val), (int(val) << 32) | int(val))
        return compiler

    def _changes(self, *specs):
        compiler = self._compiler()
        xml, mapping = compiler.compile_xml(list(specs))
        converter = xml_to_fmf.XmlToFmfCompiler()
        root = ET.fromstring("<record>" + xml + "</record>")
        records = [converter.encode_record(r, parent_id="db_changes", in_db_changes=True)
                   for r in root.find("list")]
        return records, mapping, compiler.notes

    def _value(self, records, code):
        return next(r for r in records if r.get("prty").value == code).get("nwvl").value

    def test_create_player(self):
        records, mapping, notes = self._changes(PLAYER)
        created = self._value(records, "ADDR")
        self.assertEqual(created.get("dtty").value, 1)
        self.assertEqual(created.get("dcty").value, "\x00\x00\x00\x02")
        dbid, uid = mapping["person"]["Sam Reed"]
        self.assertEqual(created.get("duni").value, (dbid, uid >> 32))
        self.assertGreaterEqual(dbid, 2_000_000_000)

        for code, number in (("Pace", 20), ("Pamc", 15), ("PDac", "15"), ("PDmv", "-3"), ("Pwes", 74), ("Ptyp", 2)):
            self.assertEqual(self._value(records, code), number, code)
        self.assertEqual(self._value(records, "Pnti").get("Nnat").value, (20, 20))
        self.assertEqual(self._value(records, "Pdob"), struct.pack("<I", (2008 << 17) | (64 << 8)))
        self.assertIn("contract_expires", notes[0])
        # nothing the caller did not ask for
        written = {r.get("prty").value for r in records}
        self.assertEqual(written, {"ADDR", "Pfna", "Psna", "Pdob", "Pnti", "Pcti", "Pwes",
                                   "Pace", "Pamc", "PDac", "PDmv", "Ptyp"})

    def test_delete_is_one_entry_like_the_editors(self):
        records, _, _ = self._changes({"table": "person", "mode": "delete", "dbid": 19337931, "rdui": 19337931})
        (record,) = records
        self.assertEqual([(f.tag, f.wtype) for f in record.fields],
                         [("dtty", 0x11), ("duni", 0x0F), ("prty", 0x02), ("nwvl", 0x03),
                          ("vers", 0x12), ("rdui", 0x01), ("ISCF", 0x03)])
        self.assertEqual(record.get("prty").value, "DELE")
        self.assertEqual(record.get("duni").value, (19337931, 19337931))
        self.assertIs(record.get("nwvl").value, True)

    def test_delete_refuses_anything_else(self):
        with self.assertRaises(ValueError):
            self._changes({"table": "person", "mode": "delete", "dbid": 1})
        with self.assertRaises(ValueError):
            self._changes({"table": "person", "mode": "delete", "dbid": 1, "rdui": 1, "attrs": {"height": 1}})

    def test_staff_uses_the_non_player_columns(self):
        records, _, _ = self._changes(STAFF)
        self.assertEqual(self._value(records, "ADDR").get("dcty").value, "\x00\x00\x00\x01")
        self.assertEqual(self._value(records, "NDde"), 12)  # staff columns are numbers
        self.assertEqual(self._value(records, "Ncra"), 110)

    def test_list_rows_carry_the_state_of_the_row(self):
        records, _, _ = self._changes(STAFF)
        rows = [r.get("nwvl").value for r in records if r.get("prty").value == "Pnph"]
        self.assertEqual([r.get("lsop").value for r in rows], [0, 1, 1, 1])
        job = rows[-1]
        self.assertEqual(job.get("valu").value, 5)
        state = job.get("olvl").value
        self.assertEqual(state.get("team").value.get("Ttea").value, (30, 30))
        self.assertEqual(state.get("tjob").wtype, fmf_codec.WT_FLAGS)
        self.assertEqual(state.get("join").value, struct.pack("<I", (2020 << 17) | (183 << 8)))

    def test_update_by_name_created_earlier(self):
        records, mapping, _ = self._changes(PLAYER, {
            "table": "player", "mode": "update", "match": "Sam Reed", "attrs": {"potential_ability": -8}})
        self.assertEqual(records[-1].get("duni").value[0], mapping["person"]["Sam Reed"][0])
        self.assertEqual(records[-1].get("nwvl").value, -8)

    def test_update_of_an_existing_person(self):
        records, _, notes = self._changes(
            {"table": "person", "mode": "update", "dbid": 7, "rdui": 9, "attrs": {"nationality": 20}})
        self.assertEqual([r.get("prty").value for r in records], ["Pnat"])
        self.assertEqual(records[0].get("duni").value, (7, 9))
        self.assertIn("Pnti", notes[0])

    def test_refusals(self):
        base = PLAYER["attrs"]
        cases = (
            ({"table": "player", "mode": "create", "attrs": {"first_name": "Sam"}}, "needs second_name"),
            ({"table": "person", "mode": "create", "attrs": base}, "needs table 'player'"),
            ({"table": "person", "mode": "update", "dbid": 1, "rdui": 1,
              "attrs": {"determination": 3}}, "ambiguous"),
            ({"table": "player", "mode": "update", "dbid": 1, "attrs": {"height": 180}}, "needs dbid plus"),
            ({"table": "player", "mode": "create", "attrs": {**base, "acceleration": 25}}, "> max"),
            ({"table": "player", "mode": "create", "attrs": {**base, "Pacc": 12}}, "unknown person field"),
        )
        for spec, message in cases:
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                self._compiler().compile_xml([spec])

    def test_pace_is_the_attribute_and_st_the_position(self):
        records, _, _ = self._changes({"table": "player", "mode": "update", "dbid": 7, "rdui": 9,
                                       "positions": {"st": 20}, "attributes": {"Pace": 14}})
        self.assertEqual(self._value(records, "Pace"), 20)
        self.assertEqual(self._value(records, "PDpc"), "14")

    def test_injury_dislike_and_award_rows_like_the_editor(self):
        records, _, _ = self._changes({"table": "player", "mode": "update", "dbid": 7, "rdui": 7, "attrs": {
            "injuries": [{"injury": 66, "severity": 3, "side": 1}],
            "disliked_people": [{"person": 85139014, "level": 70}],
            "award_bonuses": [{"award": 102406, "amount": 500}]}})

        def last(code):
            return [r.get("nwvl").value for r in records if r.get("prty").value == code][-1]

        side = last("Pijl")
        self.assertEqual((side.get("valu").wtype, side.get("valu").value), (fmf_codec.WT_STRING, "1"))
        state = side.get("olvl").value
        self.assertEqual(state.get("inju").value.get("injr").value, (66, 66))
        self.assertEqual(state.get("seve").value, 3)
        self.assertEqual(last("Pdsp").get("valu").value.get("Pers").value, (85139014, 85139014))
        self.assertEqual(last("Pabl").get("valu").value, 500)

    def test_person_fields(self):
        overview = registry.get_handler("person_fields")("player")
        self.assertIn("PDac", overview["fields"])
        self.assertNotIn("Pacc", overview["fields"])
        self.assertNotIn("NDde", overview["fields"])
        hit = people_changes.describe(dcc.db_schema.build(), "staff", "non_playing_history")["matches"][0]
        self.assertTrue(hit["row_shape_confirmed"])
        self.assertIn("tjob", hit["columns"])


if __name__ == "__main__":
    unittest.main()
