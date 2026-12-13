#!/usr/bin/env python3
"""The "is the editor running?" probe on a non-English Windows.

tasklist writes in the OEM code page, where a German "u umlaut" is byte 0x81:
invalid as UTF-8 and unmapped in cp1252. A child process plays tasklist here, so
the bytes go through the same pipe handling as in the real probe.
"""
import subprocess
import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fm27_editor_mcp import fm_tools  # noqa: E402

NOT_FOUND = (b"INFORMATION: Es werden keine Aufgaben mit den angegebenen "
             b"Kriterien ausgef\x81hrt.\r\n")
RUNNING = b'"editor.exe","4711","B\x81ro","1","12.345 K"\r\n'


class EditorProbeTest(unittest.TestCase):
    def probe(self, output):
        """Run the Windows probe against a fake tasklist writing `output`."""
        real_run = subprocess.run
        code = "import sys; sys.stdout.buffer.write(%r)" % output

        def fake_run(_cmd, **kwargs):
            return real_run([sys.executable, "-c", code], **kwargs)

        broken = []
        with mock.patch.object(threading, "excepthook", broken.append), \
                mock.patch.object(subprocess, "run", fake_run), \
                mock.patch.object(sys, "platform", "win32"):
            result = fm_tools._find_editor_pids()
        self.assertEqual(broken, [], "reading the output raised in a thread")
        return result

    def test_not_running(self):
        self.assertEqual(self.probe(NOT_FOUND), (False, []))

    def test_running_with_umlaut_in_the_line(self):
        self.assertEqual(self.probe(RUNNING), (True, ["4711"]))

    def test_no_output_is_unknown(self):
        self.assertEqual(self.probe(b""), (None, []))


if __name__ == "__main__":
    unittest.main()
