"""Model choices come from confirmed productions. Consent stays per request."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"), str(ROOT/"engine")]
import flows
import studio
import tts


class StudioPreferences(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(flows, "FDIR", Path(tmp.name)))
        self.enterContext(patch.object(flows, "FL", {}))
        self.enterContext(patch.object(flows, "_kick"))
        self.enterContext(patch.object(tts, "active_provider", return_value="minimax"))
        self.enterContext(patch.object(tts, "cfg", return_value={"key":"fixture", "default_voice":"A"}))
        models = {task:{"id":"one", "name":"One", "kind":"cli", "stamp":"private"}
                  for task in studio.MODEL_TASKS}
        self.models = self.enterContext(patch.object(studio, "routes", return_value={
            **models, "titles":{**models["titles"], "id":"two", "name":"Two"}}))

    def prefs(self):
        return studio.handle({"act":"preferences"})

    def start(self, **options):
        req = {"text":"做一个知识视频", "text_cli":"two", "voice":"local", **options}
        plan = studio.handle({**req, "act":"plan"})
        return studio.handle({**req, "act":"start", "confirmed":True,
                              "model_stamp":plan["model_stamp"], "voice_stamp":plan["voice_stamp"]})

    def test_accepted_only_across_restart(self):
        self.assertEqual(self.prefs()["text_cli"], "")
        with self.assertRaises(ValueError):
            self.start(voice="minimax")
        self.assertEqual(self.prefs()["text_cli"], "")
        row = self.start(visual=True)
        with patch.object(flows, "FL", {}):
            flows.load_all()
            flows.hide(row["id"])
            prefs = self.prefs()
            self.assertEqual(prefs["text_cli"], "two")
            self.assertEqual(prefs["voice"], "local")
            self.assertEqual(set(prefs), {"policy","text_cli","voice","cli_options"})
            self.assertNotIn("private", str(prefs))
            studio.handle({"act":"plan","text":"生成视频","policy":"metered"})
            self.assertEqual(self.prefs(), prefs)
            self.start(text_cli="", voice="minimax", voice_confirm=True)
            self.assertEqual(self.prefs()["text_cli"], "")
            self.assertEqual(self.prefs()["voice"], "service")

    def test_legacy_and_removed_connection(self):
        job = {"created":"2026-12-01 00:00:00","studio":{"mode":"tts","policy":"subscription",
               "text_cli":"two","voice":"minimax","voice_stamp":"secret"}}
        with patch.object(flows, "FL", {"old":job}):
            self.assertEqual(self.prefs()["text_cli"], "two")
            self.assertEqual(self.prefs()["voice"], "service")
            with patch.object(studio,"routes",return_value={}):
                self.assertEqual(self.prefs()["text_cli"], "")

    def test_offline_request_does_not_replace_choices(self):
        self.start()
        previous = self.prefs()
        self.start(text="离线做一个视频", script="离线测试")
        self.assertEqual(previous, self.prefs())
        self.start(text="做一条解说视频", policy="metered", allow_cost=True, voice="minimax", voice_confirm=True)
        prefs = self.prefs()
        self.assertEqual(prefs["policy"],"metered")
        self.assertEqual(prefs["text_cli"], "two")
        self.assertEqual(prefs["voice"], "service")
        with self.assertRaisesRegex(ValueError, "单独授权"):
            self.start(policy="metered")


if __name__ == "__main__":
    unittest.main(argv=["test_studio_preferences"])
