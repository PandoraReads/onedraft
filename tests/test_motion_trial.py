"""Trial and confirmation contract, with an isolated OneDraft project."""

import json
from pathlib import Path
import os
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workbench"))
PHRASE = "I ran into an old friend on my way home. 现在想一想。"
DATA = {
    "title": "在原句里认识 ran into",
    "pairs": [
        {"original": "I ran into", "gloss": "我偶然碰见了"},
        {"original": "an old friend", "gloss": "一位老朋友"},
        {"original": "on my way home.", "gloss": "在回家的路上"},
    ],
    "focus": 1,
    "note": "",
}
EVENTS = [
    {"word": "ran into", "action": "focus", "index": 1},
    {"word": "想一想", "action": "hide", "index": 1},
]


def settings():
    return {
        "id": "sample-motion",
        "title": "原句精读",
        "mode": "talking",
        "style": "neo-brutal",
        "style_custom": True,
        "aspect": "16x9",
        "script": "script.json",
        "motion_timing": "natural",
        "packaging": "od-tutorial",
    }


def script(tracked=True):
    base = {
        "id": "sample-motion",
        "mode": "own",
        "topic": "原句精读",
        "aspect": "16x9",
        "record_mode": "talking",
        "title_options": ["从一句话读懂偶遇"],
        "opening": "回家路上遇到一位朋友",
        "chapters": ["原句精读"],
        "edit_design": {"key_line": "L2", "plain_lines": ["L1"]},
        "lines": [
            {
                "id": "L1",
                "text": "今天读一句真实的英文。",
                "role": "hook",
                "chapter": 1,
                "visual": {"type": "aroll"},
            },
            {
                "id": "L2",
                "text": PHRASE,
                "role": "point",
                "keywords": ["ran into"],
                "visual": {"type": "aroll"},
            },
        ],
    }
    return {**base, "track_version": 2, "motion_shots": []} if tracked else base


def create(root, tracked=True):
    work = root / "work"
    work.mkdir(parents=True)
    (root / "raw").mkdir()

    def write(path, value):
        path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    write(root / "project.json", settings())
    write(root / "script.json", script(tracked))
    write(
        work / "align.json",
        [
            {"id": "L1", "start": 0, "end": 1.2, "span_end": 1.4},
            {"id": "L2", "start": 1.4, "end": 5.6, "span_end": 6},
        ],
    )
    write(
        work / "transcript_cut.json",
        {
            "segments": [
                {
                    "tokens": [
                        {"t": "I", "start": 1.48},
                        {"t": "ran", "start": 2.04},
                        {"t": "into", "start": 2.28},
                        {"t": "an old friend", "start": 2.62},
                        {"t": "on my way home", "start": 3.1},
                        {"t": "现在想一想", "start": 4.8},
                    ]
                }
            ]
        },
    )
    return work


class MotionTrial(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(
            patch.dict(os.environ, ONEDRAFT_DATA_DIR=str(root / "data"), ONEDRAFT_HOME=str(root / "home"))
        )
        import server

        self.server = server
        self.pid = "sample-motion"
        self.project = root / "projects" / self.pid
        self.work = create(self.project)
        self.path = self.project / "script.json"
        self.enterContext(patch.object(server, "PREVIEW", root / "preview"))
        self.enterContext(patch.object(server.P, "PROJECTS", root / "projects"))
        srv = self.enterContext(server.Server(("127.0.0.1", 0), server.H))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        self.origin = f"http://127.0.0.1:{srv.server_port}"

    def call(self, path, data=None, origin=None):
        headers = {"Content-Type": "application/json"}
        if origin:
            headers["Origin"] = origin
        request = Request(
            self.origin + path, json.dumps(data).encode() if data is not None else None, headers
        )
        with urlopen(request, timeout=40) as response:
            return json.load(response)

    def trial(self, **extra):
        request = {
            "project": self.pid,
            "line": "L2",
            "layout": "phrase-gloss",
            "data": DATA,
            "events": EVENTS,
        }
        return self.call("/api/motion-try", {**request, **extra})

    def test_inspect_try_confirm_and_preserve(self):
        before = self.path.read_bytes()
        meta = self.call("/api/motion-inspect?" + urlencode({"layout": "phrase-gloss"}))
        self.assertIn("hide", meta["capabilities"]["events"])
        self.assertIn("pairs", {x["id"] for x in meta["fields"]})
        result = self.trial()
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(result["text"], PHRASE)
        self.assertIn("/files/", result["preview"])
        self.assertIn("确认", result["check"]["summary"])
        self.assertEqual(result["aspect"], "16x9")
        self.assertAlmostEqual(result["duration"], 4.6, places=2)
        self.assertEqual([c["action"] for c in result["cues"]], ["focus", "hide"])
        for body, origin in (
            ({"receipt": result["receipt"]}, None),
            ({"receipt": result["receipt"], "confirm": True}, "https://example.invalid"),
        ):
            with self.assertRaises(HTTPError):
                self.call("/api/motion-apply", body, origin)
        self.assertEqual(self.path.read_bytes(), before)
        applied = self.call("/api/motion-apply", {"receipt": result["receipt"], "confirm": True})
        self.assertTrue(applied["ok"])
        doc = json.loads(self.path.read_bytes())
        self.assertEqual(doc["lines"], script()["lines"])
        self.assertEqual(doc["edit_design"], script()["edit_design"])
        (shot,) = doc["motion_shots"]
        self.assertEqual(shot["from"], "L2")
        self.assertEqual(shot["to"], "L2")
        self.assertEqual(shot["data"], {**DATA, "bg": "paper"})
        self.assertEqual((self.project / applied["backup"]).read_bytes(), before)
        with self.assertRaises(HTTPError):
            self.call("/api/motion-apply", {"receipt": result["receipt"], "confirm": True})

    def test_stale_script_and_bad_input(self):
        for overrides in (
            {"line": "L1"},
            {"data": {"pairs": []}},
            {"data": {**DATA, "_object_events": []}},
            {"events": [{"action": "hide", "index": 1, "word": "没有这句"}]},
            {"project": "../sample-motion"},
            {"layout": "../phrase-gloss"},
            {"style": "unknown-theme"},
            {"data": {**DATA, "alien_field": 1}},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(HTTPError):
                self.trial(**overrides)
        result = self.trial()
        doc = script()
        doc["lines"][1]["text"] += " 口播后来有改动。"
        revised = json.dumps(doc).encode()
        self.path.write_bytes(revised)
        with self.assertRaises(HTTPError) as error:
            self.call("/api/motion-apply", {"receipt": result["receipt"], "confirm": True})
        self.assertEqual(error.exception.code, 409)
        self.assertEqual(self.path.read_bytes(), revised)

    def test_stale_alignment_theme_and_hidden_track(self):
        result = self.trial()
        dry = {"receipt": result["receipt"], "confirm": True}
        with patch.object(self.server, "preview_page", return_value=("/files/changed/index.html", 4.6)):
            with self.assertRaises(HTTPError) as error:
                self.call("/api/motion-apply", dry)
            self.assertEqual(error.exception.code, 409)
        alignment = self.work / "align.json"
        rows = json.loads(alignment.read_text())
        rows[1]["span_end"] = 6.2
        alignment.write_text(json.dumps(rows))
        with self.assertRaises(HTTPError) as error:
            self.call("/api/motion-apply", dry)
        self.assertEqual(error.exception.code, 409)
        (self.project / "project.json").write_text(json.dumps({**settings(), "track_mutes": ["motion:1"]}))
        with self.assertRaises(HTTPError) as error:
            self.trial()
        self.assertIn("隐藏", json.load(error.exception)["error"])

    def test_cli_and_browser_review(self):
        import argparse
        from capture import find_chrome
        from motion_cli import add_commands, call
        from playwright.sync_api import sync_playwright

        port = self.origin.rsplit(":", 1)[1]
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="cmd", required=True)
        add_commands(lambda name, help_text: sub.add_parser(name, help=help_text))

        def cli(*args):
            return call(parser.parse_args([*args, "--port", port]))

        results = cli("motion-search", "中英对照")
        self.assertEqual(results["items"][0]["name"], "phrase-gloss")
        self.assertEqual(cli("motion-inspect", "phrase-gloss")["config"]["aspect"], "16x9")
        file = self.project.parent / "trial-config.json"
        file.write_text(json.dumps({"data": DATA, "events": EVENTS}), encoding="utf-8")
        result = cli("motion-try", self.pid, "L2", "phrase-gloss", str(file))
        before = self.path.read_bytes()
        with sync_playwright() as pw:
            with pw.chromium.launch(executable_path=find_chrome()) as browser:
                page = browser.new_page()
                page.goto(result["review"])
                page.wait_for_selector("#apply:enabled", timeout=10000)
                self.assertIn("ran into", page.locator("#line").inner_text())
                self.assertEqual(self.path.read_bytes(), before)
                page.locator("#apply").click()
                page.wait_for_selector("#status:has-text('已应用到 L2')")
                self.assertEqual(
                    json.loads(self.path.read_bytes())["motion_shots"][0]["layout"], "phrase-gloss"
                )

        with self.assertRaisesRegex(ValueError, "试配已应用"):
            cli("motion-apply", result["receipt"], "--confirm")

    def test_legacy_keeps_director_structure(self):
        doc = script(False)
        doc["lines"][1]["visual"]["title"] = {"text": "例句"}
        self.path.write_text(json.dumps(doc), encoding="utf-8")
        trial = self.trial(events=[])
        self.call("/api/motion-apply", {"receipt": trial["receipt"], "confirm": True})
        after = json.loads(self.path.read_bytes())
        self.assertNotIn("motion_shots", after)
        old = after["lines"][1].pop("visual")
        self.assertEqual(old["layout"], "phrase-gloss")
        self.assertEqual(old["title"], {"text": "例句"})
        after["lines"][1]["visual"] = doc["lines"][1]["visual"]
        self.assertEqual(after, doc)


if __name__ == "__main__":
    unittest.main()
