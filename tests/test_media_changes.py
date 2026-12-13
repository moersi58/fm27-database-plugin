"""Tests for tools/media_changes.py (media sources and journalists)."""
from __future__ import annotations

import random
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import db_changes_compiler as dcc  # noqa: E402
import fmf_codec  # noqa: E402
import media_changes  # noqa: E402
import xml_to_fmf  # noqa: E402
from fm27_editor_mcp import paths, registry  # noqa: E402

PAPER = {"table": "media_source", "mode": "create", "attrs": {
    "name": "Valley Post", "url": "www.valley.example", "types": ["newspaper"], "period": "weekly",
    "scope": "regional", "style": "broadsheet", "city": 10, "nations": [20], "clubs": [30],
    "competitions": [{"dbid": 40, "uid": (7 << 32) | 40}], "attends_press_conferences": True}}
REPORTER = {"table": "journalist", "mode": "create", "attrs": {
    "first_name": "Sam", "second_name": "Reed", "date_of_birth": "1984-05-02", "nation": 20,
    "favourite_clubs": [30], "employer": "Valley Post", "Jhon": 12}}


@unittest.skipUnless(paths.editor_fmf_path().is_file(), "FM27 editor.fmf not installed")
class TestMediaChanges(unittest.TestCase):
    def _compiler(self):
        compiler = dcc.DbChangesCompiler(rng=random.Random(3))
        # references are plain ids here: no base database needed
        compiler._resolve_entity = lambda kind, val, **kw: (
            (int(val["dbid"]), int(val["uid"])) if isinstance(val, dict) else (int(val), int(val)))
        return compiler

    def _changes(self, xml: str) -> list:
        converter = xml_to_fmf.XmlToFmfCompiler()
        root = ET.fromstring("<record>" + xml + "</record>")
        return [converter.encode_record(r, parent_id="db_changes", in_db_changes=True) for r in root.find("list")]

    def test_create_media_source_and_journalist(self):
        xml, mapping = self._compiler().compile_xml([PAPER, REPORTER])
        changes = self._changes(xml)
        created = [c.get("nwvl").value for c in changes if c.get("prty").value == "ADDR"]
        self.assertEqual([c.get("dtty").value for c in created], [7, 1])
        self.assertEqual(created[1].get("dcty").value, "\x00\x00\x00\x06")

        paper_dbid, paper_uid = mapping["media"]["Valley Post"]
        self.assertGreaterEqual(paper_dbid, 2_000_000_000)
        employer = next(c for c in changes if c.get("prty").value == "Jcem").get("nwvl").value
        self.assertEqual(employer.get("MedS").value, (paper_dbid, paper_uid >> 32))

        club = next(c for c in changes if c.get("prty").value == "Mcli" and c.get("nwvl").value.get("valu"))
        self.assertEqual(club.get("nwvl").value.get("valu").value.get("Cclu").value, 30)
        # a list row is appended first, so a newspaper needs no second record for its type
        self.assertEqual(sum(c.get("prty").value == "Mtyp" for c in changes), 1)

    def test_update_needs_ids_or_a_name_from_the_batch(self):
        with self.assertRaisesRegex(ValueError, "media_find"):
            self._compiler().compile_xml([{"table": "media_source", "mode": "update", "attrs": {"name": "X"}}])
        with self.assertRaisesRegex(ValueError, "unknown media source"):
            self._compiler().compile_xml([{**REPORTER, "attrs": {**REPORTER["attrs"], "employer": "Nobody"}}])
        xml, _ = self._compiler().compile_xml([{"table": "media_source", "mode": "update", "dbid": 5, "rdui": 9,
                                                "attrs": {"types": ["radio", "website"]}}])
        types = [c.get("nwvl").value for c in self._changes(xml)]
        self.assertEqual([t.get("valu").value for t in types if t.get("valu")], [4, 6])

    def test_rejects_unknown_attribute_and_bad_enum(self):
        for attrs, message in (({"name": "X", "colour": "red"}, "unknown media_source attribute"),
                               ({"name": "X", "style": "loud"}, "invalid")):
            with self.assertRaisesRegex(ValueError, message):
                self._compiler().compile_xml([{"table": "media_source", "mode": "create", "attrs": attrs}])

    def test_media_find_reads_back_a_built_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            xml, mapping = self._compiler().compile_xml([PAPER, REPORTER])
            source = Path(tmp) / "media.xml"
            source.write_text('<record>\n\t<integer id="version" value="3756"/>\n\t<list id="files"/>\n'
                              + xml + "</record>\n", encoding="utf-8")
            target = Path(tmp) / "media.fmf"
            xml_to_fmf.XmlToFmfCompiler().compile_file(source, target)
            found = {e["name"]: e for e in registry.media_find(str(target))}
            self.assertEqual(found["Valley Post"]["kind"], "media_source")
            self.assertEqual(found["Valley Post"]["uid"], mapping["media"]["Valley Post"][1])
            self.assertEqual(found["Sam Reed"]["kind"], "journalist")
            self.assertEqual([e["name"] for e in registry.media_find(str(target), "reed")], ["Sam Reed"])
            _, data = fmf_codec.read_fmf(target.read_bytes()).find_ext(".dbc")
            self.assertEqual(len(media_changes.media_in_fmf(target)), 2)
            self.assertTrue(fmf_codec.parse_cbd(data).db_changes)


if __name__ == "__main__":
    unittest.main()
