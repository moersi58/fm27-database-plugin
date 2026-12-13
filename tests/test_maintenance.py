#!/usr/bin/env python3
"""Cache rebuild, game folder choice and stock rule file names."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import nation_bundle  # noqa: E402
from fm27_editor_mcp import paths, registry  # noqa: E402


class TestCacheStamp(unittest.TestCase):
    def test_cache_is_stale_once_its_source_changes(self):
        with tempfile.TemporaryDirectory() as td:
            source, cache = Path(td) / "source", Path(td) / "cache.json"
            source.write_text("a")
            cache.write_text("{}")
            self.assertFalse(paths.cache_is_current(cache, 1, source))
            paths.mark_cache(cache, 1, source)
            self.assertTrue(paths.cache_is_current(cache, 1, source))
            self.assertFalse(paths.cache_is_current(cache, 2, source))
            source.write_text("longer")
            self.assertFalse(paths.cache_is_current(cache, 1, source))


class TestGameFolder(unittest.TestCase):
    def test_tools_ask_until_the_folder_is_chosen(self):
        with tempfile.TemporaryDirectory() as td:
            user = Path(td) / "game user"
            (user / "editor data").mkdir(parents=True)
            with patch.dict(os.environ, {"FM27_CACHE_DIR": str(Path(td) / "cache")}):
                os.environ.pop("FM27_GAME_USER_DIR", None)
                os.environ.pop("FM27_GAME_DATA_DIR", None)
                self.assertTrue(registry.game_folder()["ask_user"])
                self.assertTrue(registry.sync_to_game("x.fmf")["ask_user"])
                self.assertFalse(registry.game_folder(use=td)["ok"])
                chosen = registry.game_folder(use=str(user / "editor data"))
                self.assertEqual(chosen["selected"], str(user))
                self.assertEqual(paths.game_data_dir(), user / "editor data")


class TestStockRuleNames(unittest.TestCase):
    def test_highest_revision_of_the_same_rule_file_wins(self):
        members = ["comp_x_1440.dbc", "comp_x_1441.dbc", "comp_x_2028_1500.dbc"]
        self.assertEqual(nation_bundle.current_member_name("comp_x_1439.dbc", members), "comp_x_1441.dbc")
        with self.assertRaises(FileNotFoundError):
            nation_bundle.current_member_name("comp_y_1.dbc", members)


if __name__ == "__main__":
    unittest.main()
