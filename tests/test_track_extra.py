"""Offline checks for recording slots, media selection, scoped edits and catalog regeneration."""
from pathlib import Path
from unittest.mock import patch
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"workbench"),str(ROOT/"motion/tools")]
import pipeline as P
import media
import ai
import writer
import track_plan as plan
import track_motion as tm
import track_engine as engine

LINES=[{"id":f"L{i}","text":f"示例{i}"} for i in range(1,5)]
AL=[{"id":l["id"],"start":i*2,"span_end":i*2+2} for i,l in enumerate(LINES)]
R1={"id":"R1","need":"录屏 A：查询","from":"L1","to":"L2"}
R2={"id":"R2","need":"录屏 B：结果","from":"L3","to":"L4"}
DOC={"track_version":2,"lines":LINES,"screen_shots":[R1,R2]}
CAT=engine.catalog(P)


class Extra(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(patch.object(P,"PROJECTS",Path(folder.name)))
        self.path=Path(folder.name)/"p"
        (self.path/"raw").mkdir(parents=True)
        (self.path/"work").mkdir()
        self.raw=self.path/"raw/操作.mp4"
        self.raw.touch()
        self.project={"title":"演示","script":"script.json","aspect":"9x16","mode":"talking","screens":{}}
        P.jsave(self.path/"project.json",self.project)
        P.jsave(self.path/"script.json",DOC)
        P.jsave(self.path/"work/align.json",AL)

    def test_slots(self):
        self.assertEqual(P.screen_needs(DOC),["录屏 A","录屏 B"])
        with self.assertRaises(ValueError):
            engine.sources(P,"p",self.project,DOC)
        p={**self.project,"screens":{"录屏 A":self.raw.name,"录屏 B":self.raw.name}}
        with patch.object(P,"media_dur",return_value=20),patch.object(engine,"prepare_source") as prep:
            engine.sources(P,"p",p,DOC)
            self.assertEqual([call.args[1][0][1] for call in prep.call_args_list],[0,4])
        fill={"id":"R1","layout":"boil-list","data":{"items":["原文","释义"]},
              "events":[{"at":"L2","action":"reveal","index":2}]}
        with patch.object(ai,"chat_json",side_effect=[{"fills":[]},{"fills":[fill]}]), \
                patch.object(writer,"layouts_text",return_value="说明"):
            with self.assertRaises(ValueError):
                P.motion_fill("p",["录屏 A"])
            self.assertEqual(P.motion_fill("p",["录屏 A"])["filled"],["R1"])
        doc=P._script("p",self.project)
        self.assertEqual(doc["screen_shots"],[R2])
        self.assertEqual(doc["motion_shots"][0]["to"],"L2")
        self.assertTrue(P.status("p")["tracks_dirty"])
        self.assertEqual(plan.project(doc)["lines"][3]["visual"]["type"],"screen")

    def test_media(self):
        clip={"id":"M1","from":"L1","to":"L2","query":"reading book","type":"video"}
        doc={**DOC,"materials":[clip]}
        cand={"dur":8,"id":"sample"}
        with patch.object(media,"public_config",return_value={"ready":True}), \
                patch.object(media,"search",side_effect=[[],[cand]]) as search, \
                patch.object(media,"fetch",return_value=self.raw),patch.object(engine,"prepare_source"):
            with self.assertRaises(ValueError):
                engine.sources(P,"p",self.project,{**doc,"screen_shots":[]})
            for _ in range(2):
                engine.sources(P,"p",self.project,{**doc,"screen_shots":[]})
            self.assertEqual(search.call_count,2)
        with patch.object(media,"public_config",return_value={"ready":False}),self.assertRaises(ValueError):
            engine.sources(P,"p",self.project,{**doc,"screen_shots":[],"materials":[{**clip,"query":"new"}]})
        with self.assertRaises(ValueError):
            engine._raw(P,"p","../操作.mp4")
        with self.assertRaises(ValueError):
            engine.compose(P,"p",self.project,DOC,{}, {},str)

    def test_catalog(self):
        for l in CAT["layouts"]:
            path=ROOT/"motion/templates"/l["name"]/"template.html"
            if path.exists():
                self.assertEqual(l["capabilities"],tm.capabilities(l,path.read_text()))
        self.assertEqual(tm.decoded("{test"),"{test")

    def test_replace(self):
        reply={"lines":LINES[:2],"screen_shots":[{**R1,"id":"R2"}]}
        replaced=plan.replace_range(DOC,{"L1","L2"},reply)
        self.assertEqual(replaced["screen_shots"][1]["id"],"R2_n")
        plan.validate(replaced,CAT)
        with self.assertRaises(ValueError):
            plan.replace_range(DOC,{"L1","L2"},{**reply,"screen_shots":[R2]})
        self.assertTrue(plan.active(plan.director_doc({"lines":LINES})))
        self.assertTrue(plan.active(plan.director_doc({"track_version":2,"lines":[
            {**LINES[0],"visual":{"type":"broll","query":"watch"}}]})))
        with self.assertRaises(ValueError):
            plan.check_director({**DOC,"lines":[{**LINES[0],"visual":{"type":"broll"}},*LINES[1:]]},CAT)

    def test_screen_and_hidden(self):
        doc={**DOC,"record_mode":"screencast","aroll_shots":[{"id":"A1","from":"L1","to":"L2","mode":"hidden"}]}
        with patch.object(engine,"prepare_source") as prep:
            engine.sources(P,"p",self.project,{**doc,"screen_shots":[]})
            self.assertTrue(prep.call_args.args[1][0][0].is_file())
        self.assertEqual(plan.project({**doc,"screen_shots":[]})["lines"][0]["visual"]["type"],"screen")
        with self.assertRaises(ValueError):
            plan.validate({**doc,"aroll_shots":[{**doc["aroll_shots"][0],"source":"操作.mp4"}]},CAT)
        with self.assertRaises(ValueError):
            engine.update(P,"p",[])
        with self.assertRaises(ValueError):
            plan.edit(DOC,{"act":"move","id":"R2","from":"L4"})
        with self.assertRaises(ValueError):
            plan.edit(DOC,{"act":"delete","id":"missing"})


if __name__=="__main__":
    unittest.main()
