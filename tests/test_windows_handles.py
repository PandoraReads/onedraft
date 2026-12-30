"""A Windows writer must release its file handle before another process or replace can use it."""
from pathlib import Path
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "workbench"), str(ROOT / "engine")]
import track_engine
import window_preview


class WindowsHandles(unittest.TestCase):
    def test_close_before_replacing_project_index(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "索引.json"
            path.write_text("{}", encoding="utf-8")
            replace = os.replace
            stream = tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=folder, delete=False)
            def checked_replace(src, dst):
                self.assertTrue(stream.closed)
                replace(src, dst)
            with patch.object(tempfile, "NamedTemporaryFile", return_value=stream), \
                    patch.object(os, "replace", side_effect=checked_replace):
                track_engine._atomic(path, {"name": "测试"})
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"name": "测试"})
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_failed_write_preserves_original_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "index.json"
            path.write_bytes(b"{}")
            with self.assertRaises(ValueError):
                track_engine._atomic(path, {"invalid": float("nan")})
            self.assertEqual(path.read_bytes(), b"{}")
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_filter_file_is_closed_before_ffmpeg_and_removed_afterwards(self):
        with tempfile.TemporaryDirectory() as folder:
            stream = tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=folder, delete=False)
            graph = "x" * 70000
            def check(command):
                self.assertTrue(stream.closed)
                self.assertEqual(Path(command[2]).read_text(), graph)
                if command[1] == "-/filter_complex":
                    raise RuntimeError("Unrecognized option")
                self.assertEqual(command[1], "-filter_complex_script")
                return "ok"
            with patch.object(tempfile, "NamedTemporaryFile", return_value=stream):
                self.assertEqual(window_preview.render(check, ["ffmpeg", "-filter_complex", graph], folder), "ok")
            self.assertFalse(list(Path(folder).iterdir()))

    def test_windows_filter_respects_command_line_limit(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(sys, "platform", "win32"):
            command = ["ffmpeg", "-filter_complex", "x" * 34000]
            actual = window_preview.render(tuple, command, folder)
            self.assertEqual(actual[1], "-/filter_complex")
            self.assertFalse(list(Path(folder).iterdir()))


if __name__ == "__main__":
    unittest.main()
