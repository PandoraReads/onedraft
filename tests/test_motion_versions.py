"""Version choice belongs to one project and one shot. No API or model calls."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / part) for part in ("workbench", "engine", "motion/tools")]
import pipeline as P
import track_engine as tracks
import motion_versions as versions
import cut_render
import assembly


class Versions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.enterContext(patch.object(P, "PROJECTS", Path(temp.name)))
        self.enterContext(patch.object(P, "_log"))
        self.root = P.pdir("demo")
        (self.root/"work").mkdir(parents=True)
        (self.root/"raw").mkdir()
        P.jsave(self.root/"project.json", {"id":"demo","title":"跨句测试","script":"script.json",
                "aspect":"16x9","mode":"talking","aroll":"sample.mp4"})
        P.jsave(self.root/"work/align.json",[{"id":"L1","start":0,"end":2,"span_end":3}])
        self.shot={"id":"S_L1","layout":"hero-stat","mode":"full","from":"L1","to":"L1","data":{}}
        self.doc={"lines":[{"id":"L1","text":"先看一个数字"}],"track_version":2,"motion_shots":[self.shot]}
        P.jsave(self.root/"script.json",self.doc)
        self.enterContext(patch.object(P,"render_layout",side_effect=lambda *a:a[-1].write_bytes(self.video)))
        self.video=b"first"

    def render(self, value):
        self.video=value
        P.stage_layouts("demo",{})
        P.stage_broll("demo",{})

    def group(self):
        return versions.view(P,"demo",P.load("demo"),tracks.view(P,"demo")["motion_shots"])[0]

    def pick(self,group,index=0):
        versions.choose(P,"demo",{"id":group["id"],"version":group["items"][index]["version"],
                                  "revision":group["revision"]})

    def compose(self):
        timeline={"aroll":{},"duration":3,"overlays":[]}
        tracks.compose(P,"demo",P.load("demo"),self.doc,timeline,tracks._align(P,"demo"),str)
        return Path(timeline["overlays"][0]["src"]).read_bytes()

    def test_distinct_renders_selection_persists_and_can_be_reset(self):
        self.render(b"first")
        self.render(b"second")
        self.render(b"second")
        group=self.group()
        self.assertEqual(len(group["items"]),2)
        self.assertEqual(self.compose(),b"second")
        self.pick(group)
        self.assertTrue(P.status("demo")["tracks_dirty"])
        self.assertEqual(self.compose(),b"first")
        self.render(b"second")
        self.assertEqual(self.compose(),b"first")
        with self.assertRaises(ValueError):
            self.pick(group,1)
        self.pick(self.group(),1)
        self.assertEqual(self.compose(),b"second")
        self.pick(self.group())
        self.render(b"third")
        self.assertEqual(self.compose(),b"third")
        self.assertEqual(len(self.group()["items"]),3)

    def test_unavailable_assets_and_untrusted_requests(self):
        self.render(b"first")
        self.render(b"second")
        group=self.group()
        for broken in ("../unsafe.mp4","absent.mp4"):
            with self.assertRaises(ValueError):
                versions.preview(P,"demo","S_L1",broken)
        with self.assertRaises(ValueError):
            versions.preview(P,"demo","../x",group["items"][0]["version"])
        with patch.object(P,"status",return_value={"running":True}), self.assertRaises(ValueError):
            self.pick(group)
        self.pick(group)
        file=versions.preview(P,"demo","S_L1",group["items"][0]["version"])
        file.unlink()
        self.assertFalse(self.group()["items"][0]["available"])
        with self.assertRaises(ValueError):
            self.compose()
        self.pick(self.group(),1)
        self.assertEqual(self.compose(),b"second")

    def test_legacy_broll_is_visible_before_and_after_upgrade(self):
        path=self.root/"work/broll/L1.mp4"
        path.parent.mkdir()
        path.write_bytes(b"legacy")
        P.jsave(self.root/"work/broll.json",{"L1":{"motion":True,"m_mode":"custom_html","m_layout":"custom-html"}})
        P.jsave(self.root/"script.json",{"lines":[{"id":"L1","text":"one","visual":{"type":"broll"}}]})
        item=self.group()["items"][0]
        self.assertEqual(versions.preview(P,"demo","S_L1",item["version"]),path)
        versions.record_broll(P,"demo",P.load("demo"),"L1","custom-html",path)
        path.write_bytes(b"latest")
        versions.record_broll(P,"demo",P.load("demo"),"L1","custom-html",path)
        self.pick(self.group())
        self.assertEqual(versions.resolve(P,"demo",P.load("demo"),"S_L1",path).read_bytes(), b"legacy")

    def test_previous_render_and_transparency_changes(self):
        folder=self.root/"work/tracks"
        folder.mkdir()
        (folder/"motion-S_L1.mp4").write_bytes(b"earlier")
        self.assertEqual(len(self.group()["items"]),1)
        self.render(b"new")
        self.pick(self.group())
        self.assertEqual(self.compose(),b"earlier")
        P.jsave(self.root/"script.json",{**self.doc,"motion_shots":[{**self.shot,"mode":"overlay"}]})
        self.render(b"alpha")
        self.assertEqual(len(self.group()["items"]),3)
        with self.assertRaises(ValueError):
            self.pick(self.group())

    def test_legacy_and_footage_renders(self):
        line={**self.doc["lines"][0],"visual":{"type":"layout","layout":"hero-stat","overlay":False}}
        P.jsave(self.root/"script.json",{"lines":[line]})
        P.stage_layouts("demo",{})
        self.video=b"second"
        P.stage_layouts("demo",{})
        self.pick(self.group())
        selected=versions.resolve(P,"demo",P.load("demo"),"S_L1",self.root/"work/layouts/L1.mp4")
        self.assertEqual(selected.read_bytes(),b"first")
        times={"clips":[{"id":"L1","start":0,"end":3}],"payloads":{"S_L1":{}}}
        def overlay(payload):
            self.video=payload
            return cut_render.overlays(P,P.load("demo"),self.root/"work",{"motions":[self.shot]},times)[0]
        overlay(b"A")
        overlay(b"B")
        state={"version":1,"plan":{"clips":[],"motions":[self.shot]},"history":[],"redo":[]}
        P.jsave(self.root/"assembly.json",state)
        group=versions.view(P,"demo",P.load("demo"),[self.shot],footage=True)[0]
        prev=assembly.settings(P.load("demo"))
        versions.choose(P,"demo",{"id":"S_L1","version":group["items"][0]["version"],
                                  "revision":group["revision"]},footage=True)
        self.assertNotEqual(prev,assembly.settings(P.load("demo")))
        self.assertEqual(Path(overlay(b"B")["src"]).read_bytes(),b"A")
        self.assertEqual(len(self.group()["items"]),2)


if __name__ == "__main__":
    unittest.main()
