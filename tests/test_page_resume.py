"""Offline contracts for a lesson interrupted by a recording."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "workbench"), str(ROOT / "motion/tools")]
import track_plan as plan
import track_engine as engine
import track_motion as motion

CAT = json.loads((ROOT / "motion/catalog/layouts.json").read_text())
LINES = [{"id":f"L{i}", "text":"从这里讲起", "visual":{"type":"aroll"}} for i in range(1,8)]
AL = {l["id"]:{"start":2*i, "span_end":2*i+2} for i,l in enumerate(LINES)}
DATA = {"title":"演示", "items":[{"text":x,"sub":x+"说明"} for x in ("输入","检查","发布")]}
def cue(i,n,action="reveal"):
    return {"at":f"L{i}","action":action,"index":n}
A = {"id":"P","from":"L1","to":"L2","layout":"lesson-board","data":DATA,
     "events":[cue(1,1),cue(2,2),cue(2,2,"focus")]}
B = {"id":"R","from":"L3","to":"L4","layout":"lesson-board","mode":"overlay",
     "resume":"P","target":"SC","events":[cue(4,1,"focus")]}
C = {"id":"Q","from":"L6","to":"L7","layout":"lesson-board","resume":"P",
     "events":[{**cue(7,3),"word":"这里"}]}
def document(*clips):
    return {"track_version":2,"lines":LINES,"motion_shots":list(clips),
            "screen_shots":[{"id":"SC","from":"L3","to":"L4","source":"demo.mp4"}]}

class Resume(unittest.TestCase):
    def test_unordered_noncontiguous(self):
        doc=document(C,A,B)
        before=json.dumps(doc)
        plan.check_director(doc,CAT)
        payloads=engine.page_payloads(doc,AL,[{"t":"这里","start":12.6}],(1920,1080))
        self.assertEqual(payloads["P"]["_page_start"],0)
        self.assertEqual(payloads["R"]["_page_start"],4)
        self.assertEqual(payloads["Q"]["_page_start"],8)
        self.assertEqual(payloads["Q"]["_shot_seconds"],4)
        self.assertTrue(payloads["R"]["_rail"])
        self.assertFalse(payloads["Q"]["_rail"])
        self.assertEqual(payloads["Q"]["items"],DATA["items"])
        self.assertEqual(payloads["Q"]["_page_events"][-1],[10.6,"reveal",3])
        self.assertEqual(json.dumps(doc),before)
        self.assertEqual(plan.project(doc)["lines"][5]["visual"]["data"],DATA)
        self.assertEqual(plan.validate(plan.edit(doc,{"act":"delete","id":"Q"}),CAT)["motion_shots"],[A,B])
        with self.assertRaises(ValueError):
            plan.edit(doc,{"act":"delete","id":"P"})

    def test_bad_links_and_events(self):
        for patch in [{"resume":"none"},{"resume":"Q"},{"resume":"R"},{"resume":[]},
                      {"layout":"numbered-list"},{"data":{"title":"错"}},{"style":"swiss"},
                      {"from":"L1","layer":2},{"events":[cue(6,2)]},
                      {"events":[cue(6,3,"focus"),cue(7,3)]}]:
            with self.subTest(patch=patch),self.assertRaises(ValueError):
                plan.validate(document(A,B,{**C,**patch}),CAT)
        for data in [{},{"items":[{}]},{"items":[{"text":"a"}]*8},
                     {"items":[{"text":"a","sub":42}]},{"items":[{"text":" "*4}]}]:
            with self.assertRaises(ValueError):
                plan.validate(document({**A,"events":[],"data":data}),CAT)
        with self.assertRaises(ValueError):
            plan.validate(document({**A,"layout":"evidence-focus","events":[]}),CAT)
        with self.assertRaises(ValueError):
            plan.validate(document({**A,"layout":"screen-annotate","mode":"overlay","data":{},
                "events":[{"at":"L1","action":"circle"}]},{**C,"layout":"screen-annotate",
                "mode":"overlay","events":[{"at":"L6","action":"box"}]}),CAT)
        plan.validate(document({**A,"events":[cue(2,3,"focus")]}),CAT)

    def test_resumed_native_pages_and_remap(self):
        a={**A,"layout":"numbered-list","style":"swiss"}
        c={**C,"layout":"numbered-list"}
        original=document(c,a)
        plan.validate(original,CAT)
        outputs=engine.page_payloads(original,AL,[],(1920,1080))
        self.assertEqual(outputs["Q"]["_item_times"][2],6)
        self.assertEqual(outputs["P"]["_item_times"],outputs["Q"]["_item_times"])
        self.assertEqual(outputs["Q"]["_page_start"],4)
        self.assertEqual(outputs["Q"]["_page_seconds"],8)
        self.assertEqual(outputs["Q"]["_focus_times"],[[2,2]])
        self.assertNotIn("_page_start",engine.page_payloads(document(a),AL,[],(1920,1080))["P"])
        with self.assertRaises(ValueError):
            plan.scoped(original,{"L1","L2"})
        original=document({**a,"id":"P","from":"L5","to":"L5","events":[]})
        combined=plan.replace_range(original,{"L1","L2","L6","L7"},
            {**document(a,c),"screen_shots":[]})
        self.assertEqual(combined["motion_shots"][-1]["resume"],"P_n")

    def test_resume_from_overview(self):
        a={**A,"events":[]}
        plan.validate(document(a,{**C,"events":[cue(7,3,"focus")]}),CAT)
        with self.assertRaisesRegex(ValueError,"首镜头"):
            plan.validate(document(a,C),CAT)

    def test_page_duration_is_numeric(self):
        from render_motion import page_html
        with self.assertRaises(ValueError):
            page_html("__DUR__",{"_page_seconds":"1+2"},4)

    def test_page_in_director_check(self):
        import check_script as check
        import director_review as review
        head={**A,"data":{**DATA,"title":"标题"*16}}
        sc=plan.project({**document(head,B),"edit_design":{"key_line":"L2"}})
        warnings=[]
        check.edit_check(sc,[],warnings)
        self.assertEqual(warnings,[])
        self.assertTrue(any("阅读" in w for w in review.audit(sc,AL)))
        self.assertFalse(any("阅读" in w for w in review.audit(document(head,B,C),AL)))
        other={**B,"id":"X","data":DATA}
        independent={k:v for k,v in other.items() if k!="resume"}
        check.edit_check(plan.project({**document(A,independent),"edit_design":{"key_line":"L2"}}),[],warnings)
        self.assertTrue(any("L3" in w for w in warnings))
        jobs=check.preview_jobs(sc)
        self.assertEqual([j[0] for j in jobs],["P","R"])
        self.assertTrue(jobs[1][2]["_rail"])
        self.assertGreater(jobs[1][2]["_page_start"],0)

    def test_catalog(self):
        for nm in ("lesson-board","transfer-board","evidence-focus"):
            layout=next(l for l in CAT["layouts"] if l["name"]==nm)
            self.assertTrue(layout["capabilities"]["resume"])
            self.assertTrue(layout["intents"])
            self.assertIn("focus",layout["capabilities"]["events"])
            sample=json.loads((ROOT/layout["examples"][0]).read_text())
            plan.validate(document({**A,"layout":nm,"data":sample}),CAT)

if __name__=="__main__":
    unittest.main()
