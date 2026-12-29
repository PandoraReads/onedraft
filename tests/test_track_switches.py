"""Track mutes are per project and must not mutate the edit decisions."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workbench"))
import pipeline as P
import track_engine as te
import track_switches as switches


class Switches(unittest.TestCase):
    def test_legacy_state_and_stale_output(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(P, "PROJECTS", Path(tmp)):
            pid = P.create("轨道测试")
            other = P.create("另一个项目")
            def flip(key, enabled, revision=None):
                return te.update(P, pid, {"act":"switch", "track":key, "enabled":enabled,
                                          "revision":revision or te.view(P, pid)["revision"]})
            old = te.view(P, pid)["revision"]
            for key, value in [("fake", False), ("script", False), ("motion:5", False), ("cap", "false")]:
                with self.assertRaises(ValueError):
                    flip(key, value)
            flip("cap", False)
            self.assertFalse((P.pdir(pid)/"script.json").exists())
            self.assertTrue(P.status(pid)["tracks_dirty"])
            self.assertFalse(P.load(other).get("track_mutes"))
            with self.assertRaises(ValueError):
                flip("cap", True, old)
            with self.assertRaises(ValueError):
                te.require_current(P, pid, P.load(pid), {})
            flip("cap", True)
            self.assertFalse(P.load(pid).get("track_mutes"))

    def test_legacy_broll_never_switches_to_muted_motion(self):
        import media
        with tempfile.TemporaryDirectory() as tmp, patch.object(P, "PROJECTS", Path(tmp)):
            pid = P.create("无可用素材")
            P.jsave(P.pdir(pid)/"project.json", {**P.load(pid), "script":"script.json",
                                                "track_mutes":["motion:1"]})
            P.jsave(P.pdir(pid)/"script.json", {"lines":[{"id":"L1","text":"书架",
                    "visual":{"type":"broll","query":"shelf"}}]})
            P.jsave(P.W(pid)/"align.json", [{"id":"L1","start":0,"span_end":2}])
            for ready in (False, True):
                with patch.object(media, "public_config", return_value={"ready":ready}), \
                     patch.object(media, "config", return_value={}), \
                     patch.object(media, "search", return_value=[]), \
                     patch.object(P, "_motion_clip") as render:
                    try:
                        P.stage_broll(pid, {"log":[]})
                    except P.Skip:
                        self.assertFalse(ready)
                    render.assert_not_called()
                    self.assertFalse(P.jload(P.W(pid)/"broll.json", {}).get("L1", {}).get("motion"))

    def test_overlay_dependencies_and_independent_layers(self):
        doc = {"materials":[{"id":"M"}], "screen_shots":[{"id":"R"}],
               "aroll_shots":[{"id":"A","mode":"pip"}],
               "motion_shots":[{"id":"X","target":"M"},{"id":"Y","layer":2},
                               {"id":"Z","layer":3,"target":"R"}]}
        p = {"track_mutes":["materials","motion:2"]}
        self.assertEqual(switches.hidden_clips(p,doc), {"M","X","Y"})
        self.assertEqual(switches.hidden_clips({},doc), set())
        self.assertEqual(switches.hidden_clips({"track_mutes":["screen_shots"]},doc), {"R","Z"})

    def test_packaging_and_sound(self):
        tl = {"captions":{"keyword_list":["词"]}, "captions_bi":{"src":"bi"},
              "titles":[{"kw":True},{"text":"标题"}], "effects":[{}], "sfx":[{}],
              "sfx_auto":{"titles":True}, "bgm":{"music":"demo"},
              "aroll":{"camera_spans":[{}],"pip_src":"webcam","pip_spans":[[0,1]]}}
        before = json.dumps(tl)
        p = {"track_mutes":["cap","pfx","camfx","cam","sfx","aud","kw","main"]}
        result = switches.output(p,tl)
        self.assertEqual(json.dumps(tl), before)
        for key in ("effects","sfx","sfx_auto","bgm","captions"):
            self.assertFalse(result.get(key))
        self.assertTrue(result.get("captions_bi"))
        self.assertEqual(result["titles"],[{"text":"标题"}])
        self.assertEqual(result["aroll"]["volume"],0)
        self.assertTrue(result["aroll"]["hide_video"])
        for key in ("camera_spans","pip_spans","pip_src"):
            self.assertFalse(result["aroll"].get(key))
        other = switches.output({"track_mutes":["cap2","kw"]},tl)
        self.assertFalse(other.get("captions_bi"))
        self.assertFalse(other["captions"].get("keyword_list"))
        self.assertEqual(switches.output({},tl),tl)


if __name__ == "__main__":
    unittest.main()
