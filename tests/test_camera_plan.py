"""Offline checks from the director's structured response to the rendered camera spans."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in ("workbench", "engine", "motion/tools")]
import director as D
import writer
import pipeline as P


class CameraPlan(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.enterContext(patch.object(D.SL, "STATE", self.folder/"skills.json"))
        self.enterContext(patch.object(P, "PROJECTS", self.folder))
        self.lines = [{"id": f"L{i+1}", "text": t, "role": "point"} for i,t in
                      enumerate(("先看原来的说法", "这里才是关键", "再看另一个例子", "最后回到全貌"))]
        self.doc = {"aspect":"9x16","record_mode":"talking","track_version":2,"lines":self.lines}
        self.context = D.brief({"video_type":"explainer"},self.doc,self.folder)
        self.rows = {l["id"]:{"id":l["id"], "shot":"L1" if i<3 else "L4", "suit":"aroll"}
                     for i,l in enumerate(self.lines)}
        self.cue = {"camera":"push_in","camera_word":"关键","camera_why":"引出核心判断"}
        self.align = {l["id"]:{"start":i*2,"end":i*2+1.9,"span_end":i*2+2} for i,l in enumerate(self.lines)}

    def finish(self, doc=None, context=None, **update):
        by_id = {key:{**row, **update.get(key,{})} for key,row in self.rows.items()}
        plan = D.normalize(self.lines,by_id,{})
        return D.finish(doc or self.doc, context or self.context, plan)

    def test_planner_keeps_camera_and_reason(self):
        self.assertIn("口播运镜", self.context["skills"])
        for stage in D.SL.STAGES:
            self.assertIn("口播运镜", D.SL.prompt(self.context["selected"],stage))
        plan = {}
        with patch.object(writer.ai,"chat_json",return_value={"items":[{**self.rows["L2"],**self.cue}]}) as ai:
            writer.plan_layouts_for_director(self.lines,context=self.context,planning=plan)
        self.assertIn("camera_word",ai.call_args.args[2])
        self.assertEqual(plan["items"][0]["camera"],"push_in")
        out = self.finish(L2=self.cue,L3={"camera":"punch_in"})
        self.assertEqual([l["id"] for l in out["lines"] if l.get("camera")],["L2"])
        camera = out["lines"][1]["camera"]
        self.assertEqual((camera["word"],camera["until"],camera["why"]),("关键","L3","引出核心判断"))
        self.assertEqual(self.doc["lines"],self.lines)
        self.assertFalse(any(l.get("camera") for l in self.lines))

    def test_hold_hidden_covered_and_locked_out_modes(self):
        for setting in ({"materials":[{"from":"L2","to":"L3"}]},
                        {"screen_shots":[{"from":"L2","to":"L3"}]},
                        {"aroll_shots":[{"from":"L2","to":"L2","mode":"pip"}]},
                        {"motion_shots":[{"from":"L2","to":"L2","mode":"full"}]},
                        {"edit_design":{"plain_lines":["L2"]}}):
            with self.subTest(setting=setting):
                self.assertFalse(self.finish({**self.doc,**setting},L2=self.cue)["lines"][1].get("camera"))
        for mode in ("tts","screencast","footage"):
            b = D.brief({"record_mode":mode},self.doc,self.folder)
            self.assertNotIn("口播运镜",b["skills"])
            self.assertFalse(self.finish(context=b,L2=self.cue)["lines"][1].get("camera"))
        keyed = {**self.doc,"edit_design":{"key_line":"L2"}}
        self.assertFalse(self.finish(keyed,L2={"camera":"hold"})["lines"][1].get("camera"))
        self.assertTrue(self.finish(keyed)["lines"][1].get("camera"))
        off = {**self.context,"selected":[s for s in self.context["selected"] if s["id"]!="camera"]}
        self.assertFalse(self.finish(keyed,off,L2=self.cue)["lines"][1].get("camera"))

    def test_visibility_and_trigger(self):
        from camera_plan import resolve
        out = self.finish(L2=self.cue,L4={"camera":"pull_out"})
        tl = {"duration":8, "aroll":{"camera_spans":[],"pip_spans":[[5,6]]},"overlays":[]}
        tokens = [{"t":"关键","start":2.66}]
        spans = resolve(out,tl,self.align,tokens)
        self.assertAlmostEqual(spans[0]["start"],2.66)
        self.assertEqual(spans[0]["mode"],"push_in")
        self.assertTrue(all(s["end"]<=5 or s["start"]>=6 for s in spans))
        self.assertTrue(all(a["end"]<=b["start"] for a,b in zip(spans,spans[1:])))
        self.assertEqual(spans[-1]["to"],1)
        self.assertLessEqual(spans[0]["to"],1.1)
        overlay = {"start":2,"end":6,"track":"素材"}
        masked = resolve(out,{**tl,"overlays":[overlay]},self.align,tokens)
        self.assertFalse(any(s["id"]=="L2" for s in masked))
        transparent = resolve(out,{**tl,"overlays":[{**overlay,"blend":"alpha"}]},self.align,tokens)
        self.assertEqual(transparent,spans)
        self.assertFalse(resolve(out,{**tl,"track_mutes":["camfx"]},self.align,tokens))
        self.assertFalse(resolve(out,{**tl,"aroll":{"hide_video":True}},self.align,tokens))
        self.assertEqual(resolve(out,tl,self.align,[])[0]["start"],2)

    def test_static_preference_and_bad_input(self):
        from camera_plan import resolve
        context = D.brief({"visual_req":"全片固定机位，不要运镜"},self.doc,self.folder)
        self.assertFalse(self.finish(context=context,L2=self.cue)["lines"][1].get("camera"))
        out = self.finish(L2={**self.cue,"camera_word":"外来词"})
        self.assertEqual(out["lines"][1]["camera"]["word"],"")
        invalid = {"lines":[{"id":"L1","camera":{"mode":"push_in","planned":True,"word":1,"until":[]}}]}
        self.assertEqual(resolve(invalid,{"duration":5,"aroll":{}},self.align,[]),[])
        closed = self.finish({**self.doc, "motion_shots":[{"from":"L3","to":"L3","mode":"full"}]}, L2=self.cue)
        self.assertEqual(closed["lines"][1]["camera"]["until"],"L2")
        punch = self.finish(L1={"camera":"punch_in"})
        span = resolve(punch,{"duration":8,"aroll":{}},self.align,[])[0]
        self.assertEqual(span["scale"],1.12)
        self.assertEqual(resolve(punch,{"duration":.35,"aroll":{}},self.align,[]),[])

    def test_pipeline_across_sentences_and_cuts(self):
        p = {"id":"c","title":"测试","aroll":"talk.mov","mode":"talking","aspect":"9x16","script":"script.json"}
        project = self.folder/"c"
        work = project/"work"
        work.mkdir(parents=True)
        P.save("c",p)
        doc = self.finish(L2=self.cue)
        P.jsave(project/"script.json",doc)
        P.jsave(work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":3},{"src_start":4,"src_end":9}]})
        P.jsave(work/"align.json",[{"id":k,**v} for k,v in self.align.items()])
        P.jsave(work/"transcript_cut.json",{"segments":[{"tokens":[{"t":"关键","start":2.66}]}]})
        P.jsave(work/"captions.json",{"captions":[]})
        with patch.object(P.TE,"compose"), patch.object(P,"edit_report",return_value=[]):
            P.stage_timeline("c",{"log":[]})
        spans = json.loads((work/"timeline.json").read_text())["aroll"]["camera_spans"]
        self.assertEqual(spans[0]["start"],2.66)
        self.assertEqual(spans[-1]["end"],6)
        self.assertEqual(spans[0]["mode"],"push_in")
        self.assertEqual(spans[-1]["scale"],spans[0]["to"])


if __name__=="__main__":
    unittest.main()
