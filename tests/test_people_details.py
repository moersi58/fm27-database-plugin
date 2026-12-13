"""Tests for tools/people_details.py on a hand-built record."""
from __future__ import annotations

import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import people_details as details  # noqa: E402

INDEX, TEAM = 4711, 918


def _date(year: int, day: int) -> bytes:
    return struct.pack("<HH", day, year)


def _record() -> tuple[bytes, int]:
    block = bytearray(details.BLOCK_SIZE)
    block[0] = 2
    struct.pack_into("<4Hh", block, 1, 130, 135, 105, 135, -8)
    block[31:46] = bytes(range(1, 16))
    block[46:100] = bytes(n % 21 for n in range(54))
    struct.pack_into("<HB", block, 128, 183, 3)

    contract = bytearray(60)
    contract[0:4] = _date(2028, 182)
    contract[19:23] = _date(2025, 101)
    contract[26] = 31
    contract[43:59] = struct.pack("<IIII", INDEX, 802, TEAM, 32949)
    joined = details._JOIN_BEFORE + _date(2022, 182) + details._JOIN_AFTER

    head = struct.pack("<I", INDEX) + bytes(block) + joined + bytes(contract)
    marker = struct.pack("<II", 145, 771) + bytes((6, 13, 15, 14, 16, 2, 3, 8))
    return head + marker, len(head)


class TestPeopleDetails(unittest.TestCase):
    def test_player_values(self):
        data, start = _record()
        values = details.decode(details.player_block(data, start, INDEX), details.personality(data, start))
        self.assertEqual((values["current_ability"], values["potential_ability"]), (135, -8))
        self.assertEqual((values["home_reputation"], values["current_reputation"]), (130, 135))
        self.assertEqual((values["height"], values["body_type"]), (183, "mesomorph"))
        self.assertEqual((values["positions"]["gk"], values["positions"]["dl"], values["positions"]["wbr"]),
                         (1, 3, 15))
        self.assertEqual(values["attributes"]["PDdr"], 1)
        self.assertEqual(len(values["attributes"]), 54)
        self.assertEqual(values["personality"]["Pcvy"], 8)

    def test_contract(self):
        data, start = _record()
        self.assertEqual(details.contracts(data, start, INDEX, {TEAM}), [{
            "team_dbid": TEAM, "wage": 32949, "date_joined": "2022-07-01",
            "contract_signed": "2025-04-11", "contract_expires": "2028-06-30", "squad_number": 31}])
        self.assertEqual(details.contracts(data, start, INDEX, {1}), [])

    def test_non_player_has_no_block(self):
        data, start = _record()
        self.assertIsNone(details.player_block(data, start, INDEX + 1))


if __name__ == "__main__":
    unittest.main()
