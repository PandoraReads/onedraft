"""Exercise the actual render clocks with local transient fixtures only."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest
import wave
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"workbench"),str(ROOT/"engine")]
import rhythm as R
import studio
import pace_plan as plan

class Rhythm(unittest.TestCase):
    def setUp(self):
        self.tl={"duration":30,"aroll":{"cuts":[{"src_start":0,"src_end":30}],
                    "camera_spans":[{"id":"A","mode":"push_in","start":3.9,"end":5.91},
                                    {"id":"A","phase":"hold","start":5.91,"end":7}]},
                 "captions":{"src":"unchanged"},"transitions":[],"titles":[{"kw":True,"start":3.93,"end":5}],
                 "stickers":[{"at":4.08}],"overlays":[]}
        self.clock=R.clock({"pace":"strong"},30,[4,6,10,15],[])
        self.al={"A":{"start":0,"span_end":3.91},"B":{"start":3.91,"span_end":8}}
        self.shot={"id":"S","layout":"lesson-board","from":"A","to":"B","events":[
            {"at":"B","action":"reveal","index":1}]}

    def test_modes(self):
        self.assertEqual(R.setting({"beat_cut":True}),"light")
        self.assertEqual(R.setting({}),"natural")
        self.assertEqual(studio.intent("强节奏短片")["pace"],"strong")
        self.assertEqual(studio.intent("音乐驱动的 Vlog")["pace"],"music")
        self.assertEqual(studio.intent("不要卡点转场")["pace"],"natural")
        self.assertEqual(studio.plan({"text":"制作视频","pace":"light"})["pace"],"light")
        with self.assertRaises(ValueError): studio.plan({"text":"制作视频","pace":["invalid"]})
        with self.assertRaises(ValueError): R.setting({"pace":"unknown"})
        for kind,length,want in (("social",30,"strong"),("vlog",75,"music"),("tutorial",600,"light")):
            self.assertEqual(R.clock({"pace":"auto","video_type":kind},length,[4,5],[])["mode"],want)
        self.assertIsNone(R.clock({"pace":"natural"},10,[2],[]))

    def test_sync(self):
        original=copy.deepcopy(self.tl)
        changed=R.arrange(self.tl,{"pace":"strong"},{},{},[],clock_data=self.clock)
        self.assertEqual(self.tl,original)
        for k in ("duration","captions","transitions"): self.assertEqual(changed[k],original[k])
        self.assertEqual(changed["titles"][0]["start"],4)
        self.assertEqual(changed["stickers"][0]["at"],4)
        self.assertEqual(changed["aroll"]["camera_spans"][0]["end"],6)
        self.assertEqual(changed["aroll"]["camera_spans"][1]["start"],6)
        self.assertEqual(changed["aroll"]["cuts"],original["aroll"]["cuts"])
        self.assertEqual(R.arrange(self.tl,{}, {},{},[]),original)
        absent=R.arrange(self.tl,{"pace":"music"},{},self.al,[])
        self.assertEqual(absent["transitions"],[])
        self.assertEqual(absent["rhythm"]["basis"],"无可靠节拍")
        self.assertEqual(absent["titles"],original["titles"])

    def test_pre_render(self):
        doc={"motion_shots":[self.shot],"materials":[{"from":"A","to":"A","id":"a"},{"from":"B","to":"B","id":"b"}]}
        timed,ranges,report=plan.align(doc,self.al,[],self.clock)
        self.assertAlmostEqual(timed["motion_shots"][0]["events"][0]["offset"],.09)
        self.assertEqual(ranges,{"a":(0,4),"b":(4,8)})
        self.assertEqual(report["动效"],1)
        locked={**doc,"edit_design":{"plain_lines":["A"]}}
        self.assertEqual(plan.align(locked,self.al,[],self.clock)[1]["a"],(0,3.91))
        self.assertNotIn("offset",self.shot["events"][0])

    def test_footage(self):
        rows=[{"id":k,"start":a,"end":b,"in":0,"out":b-a,"source":"img","speed":1,"volume":0}
              for k,a,b in (("A",0,3.9),("B",3.9,8))]
        times={"clips":rows,"words":[],"sounds":[],"duration":8,"payloads":{}}
        changed=plan.footage(times,{},self.clock)
        self.assertEqual(changed["clips"][0]["end"],4)
        self.assertEqual(changed["clips"][1]["start"],4)
        self.assertEqual(changed["duration"],8)
        for field in ({"locks":["video"]},{"volume":1},{"basis":"screen"},{"caption":"字幕"}):
            protected={**times,"clips":[{**rows[0],**field},rows[1]]}
            self.assertEqual(plan.footage(protected,{},self.clock)["clips"],protected["clips"])
        self.assertIs(plan.footage(times,{},None),times)

    def test_anchor_and_guardrails(self):
        doc={"edit_design":{"key_line":"B"}}
        p={"pace":"music","bgm":"transients"}
        with patch("rhythm.music_points",return_value=([3.8,4.3,5.3],[4.3])),patch("audio_lib.lookup",return_value=("", "", "ticks")):
            clock=R.project_clock(p,8,[],doc,self.al)
            self.assertAlmostEqual(clock["offset"],.39)
            self.assertIn(3.91,clock["beats"])
            result=R.arrange({**self.tl,"bgm":{"music":"transients"}},p,doc,self.al,[],clock_data=clock)
            self.assertAlmostEqual(result["bgm"]["offset"],.39)
            self.assertEqual(R.project_clock({**p,"pace":"light"},8,[],doc,self.al)["offset"],0)
        cam={"motion":"push_in","duration":1.9}
        updated,delay=plan.lens_cue(cam,0,4,7,self.clock)
        self.assertAlmostEqual(updated["duration"],2)
        self.assertEqual(delay,0)
        self.assertEqual(plan.lens_cue(cam,0,4,7,None),(cam,0))
        tl={**self.tl,"duration":120,"transitions":[{"name":"叠化","at":4.09},{"name":"推近","at":6.08,"manual":True}]}
        output=R.arrange(tl,p,{},self.al,[],clock_data=self.clock)
        self.assertEqual([s["at"] for s in output["transitions"]],[4,6.08])
        shot={**self.shot,"mode":"overlay","from":"B","events":[]}
        _,spans,_=plan.align({"motion_shots":[shot]},self.al,[],self.clock)
        self.assertEqual(spans["S"],(4,8))
        self.assertTrue(R.report(output["rhythm"]))
        self.assertIn("gblur",R.preview(output["transitions"]))

    def test_directions_and_safety(self):
        import pipeline as P
        import project_controls as controls
        self.assertEqual(controls.patch_settings(P,{},{"pace":"music"}),{"pace":"music"})
        with self.assertRaises(ValueError):
            controls.patch_settings(P,{},{"pace":"xx"})
        self.assertIn("强节奏",R.guidance({"pace":"strong"}))
        self.assertEqual(R.guidance({}),"")
        shot={**self.shot,"events":[{"at":"B","action":"reveal","index":1,"offset":.05}]}
        view,_,_=plan.align({"motion_shots":[shot]},self.al,[],self.clock)
        self.assertEqual(view["motion_shots"],[shot])
        self.assertEqual(plan.project({},view,self.al,[])[0],view)
        rows=[{"id":k,"start":a,"end":b,"in":0,"out":b-a,"source":"img","speed":1,"volume":0}
              for k,a,b in (("A",0,3.9),("B",3.9,8))]
        sound={"id":"M","start":0,"end":8,"in":1,"role":"music","source":"ticks","anchor":"A","volume":1}
        fx={**sound,"id":"F","role":"effect","start":4.05,"end":4.8}
        times={"clips":rows,"words":[],"sounds":[sound,fx],"duration":8,"payloads":{}}
        with patch("cut_index.raw",return_value="test"),patch("rhythm.music_points",return_value=([4,6],[6])):
            c=plan.footage_clock(P,"p",{"pace":"strong"},times)
            self.assertEqual(c["beats"],[4,6])
            self.assertIsNone(plan.footage_clock(P,"p",{},times))
        result=plan.footage(times,{},self.clock)
        self.assertEqual(result["sounds"][1]["start"],4)
        self.assertEqual(result["sounds"][0],sound)
        self.assertFalse(R.clock({"pace":"strong"},4,[],[])["beats"])
        self.assertEqual(R.clock({"pace":"strong"},4,[],[{"start":1,"end":1.1},{"start":2}])["basis"],"口播停顿")
        self.assertEqual(R.music_points("/missing/audio",30),([],[]))
        self.assertEqual(R.timed_effects({},[fx]),[fx])
        self.assertEqual(R.report(None),"")
        self.assertIn("brightness",R.preview([{"name":"叠化","at":3}]))
        self.assertEqual(R.preview([{"name":"左移","at":3}]),"")

    def test_legacy_and_sticker_safety(self):
        page={"_item_times":[.1,3.91,4.6],"_focus_times":[[0,1],[3.91,2]],"_shot_seconds":8}
        timed=plan.page_cues(page,0,self.clock,[])
        self.assertEqual(timed["_item_times"][1],4)
        self.assertEqual(timed["_focus_times"][1][0],4)
        self.assertGreater(timed["_item_times"][2],4)
        close={**page,"_item_times":[.1,3.91,4.02]}
        pair=plan.page_cues(close,0,self.clock,[])["_item_times"]
        self.assertLess(pair[1],pair[2])
        self.assertEqual(plan.page_cues(page,0,self.clock,[(3,5)]),page)
        self.assertEqual(R.sticker_at(self.clock,3.9,[]),4)
        self.assertEqual(R.sticker_at(self.clock,3.9,[(4,6)]),3.9)
        self.assertEqual(R.sticker_at(None,3.9,[]),3.9)

    def test_transients(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"ticks.wav"
            x=np.zeros(8000*8,dtype="<i2")
            x[800::4000]=24000
            with wave.open(str(path),"wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(8000)
                f.writeframes(x.tobytes())
            points=R.beats(path,8)
            self.assertGreater(len(points),10)
            with patch("audio_lib.lookup",return_value=("","",path)):
                p={"pace":"music","bgm":"fixture"}
                c=R.project_clock(p,16,[])
                self.assertGreater(max(c["beats"]),14)
                self.assertFalse(R.project_clock({**p,"track_mutes":["aud"]},16,[])["beats"])
                effects=R.timed_effects({"rhythm":self.clock},[{"at":4.08,"sound":"fx"}])
                self.assertAlmostEqual(effects[0]["at"],3.9,places=2)

if __name__=="__main__":
    unittest.main()
