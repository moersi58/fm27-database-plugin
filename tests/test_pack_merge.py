"""Tests for tools/pack_merge.py on small hand-built packs (no game files needed)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import fmf_codec as fc  # noqa: E402
import pack_merge  # noqa: E402


def rec(*fields):
    return fc.TlvRecord([fc.TlvField(*f) for f in fields])


def change(dbid, prop, wtype, value, rdui=1, table=3):
    return rec(("dtty", fc.WT_INT8, table), ("duni", fc.WT_PAIR32, (dbid, rdui)), ("prty", fc.WT_FLAGS, prop),
               ("nwvl", wtype, value), ("rdui", fc.WT_INT32, 5))


def create(dbid, uid_rdui, table=3):
    row = rec(("dtty", fc.WT_INT8, table), ("duni", fc.WT_PAIR32, (dbid, uid_rdui)))
    return change(1, "ADDR", fc.WT_RECORD, row, table=55)


def row(dbid, prop, value):
    """A list row: append a blank one, then fill it."""
    blank = change(dbid, prop, fc.WT_RECORD, rec(("lsop", fc.WT_INT8, 0)))
    filled = change(dbid, prop, fc.WT_RECORD, rec(("valu", fc.WT_INT16, value), ("lsop", fc.WT_INT8, 1)))
    return [blank, filled]


def rules_file(comp, level):
    return fc.TlvValue(fc.WT_RECORD, rec(("ftye", fc.WT_INT8, 2), ("comp", fc.WT_PAIR32, (comp, 1)),
                                         ("levl", fc.WT_INT8, level)))


class TestPackMerge(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def _pack(self, name, changes, files=()):
        doc = fc.CbdDocument(header=rec(("dchc", fc.WT_UINT64, len(changes))),
                             meta=rec(("fles", fc.WT_LIST, list(files))), db_changes=changes)
        path = self.dir / f"{name}.fmf"
        pack_merge.write(doc, {}, path, name, "", "test")
        return path

    def test_identical_changes_are_kept_once_and_rows_add_up(self):
        a = self._pack("a", [create(100, 7), change(100, "Cnam", fc.WT_STRING, "Town"), *row(1, "Cafl", 1)])
        b = self._pack("b", [create(100, 7), change(100, "Cnam", fc.WT_STRING, "Town"),
                             *row(1, "Cafl", 1), *row(1, "Cafl", 2)])
        report, doc, _ = pack_merge.merge([a, b])
        self.assertTrue(report["ok"], report)
        self.assertEqual(len(doc.db_changes), 6)  # create, name, two rows
        self.assertEqual(doc.header.get("dchc").value, 6)

    def test_different_values_block_until_a_side_wins(self):
        a = self._pack("a", [change(1, "Cnam", fc.WT_STRING, "First")], [rules_file(5, 1)])
        b = self._pack("b", [change(1, "Cnam", fc.WT_STRING, "Old"), change(1, "Cnam", fc.WT_STRING, "Second")],
                       [rules_file(5, 2)])
        report, doc, _ = pack_merge.merge([a, b])
        self.assertIsNone(doc)
        self.assertEqual([c["kind"] for c in report["conflicts"]], ["value", "rules_file"])
        for prefer, name, level in (("first", "First", 1), ("last", "Second", 2)):
            report, doc, _ = pack_merge.merge([a, b], prefer)
            self.assertTrue(report["ok"])
            self.assertEqual(doc.db_changes[-1].get("nwvl").value, name)
            self.assertEqual(len(doc.meta.get("fles").value), 1)
            self.assertEqual(doc.meta.get("fles").value[0].value.get("levl").value, level)

    def test_two_rows_under_one_id_cannot_be_resolved(self):
        a = self._pack("a", [create(100, 7)])
        b = self._pack("b", [create(100, 8)])
        report, doc, _ = pack_merge.merge([a, b], "last")
        self.assertIsNone(doc)
        self.assertEqual(report["conflicts"][0]["kind"], "id_collision")


if __name__ == "__main__":
    unittest.main()
