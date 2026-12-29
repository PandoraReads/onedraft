"""Offline clips, interview/screen sync, version history and optional AI planning."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"workbench"))
import pipeline as P
import assembly as app
import cut_plan as plan
import cut_select as select
import cut_index as bank

def asset(name, seconds, sound=True):
    return dict(name=name, duration=seconds, audio=sound, kind="video", shots=[
        dict(start=0,end=seconds,label="现场",tag="keep")], words=[], stamp="demo")

FILES={"a.mp4":asset("a.mp4",32,False),"b.mp4":asset("b.mp4",12)}
A={"id":"A","source":"a.mp4","in":1.1,"out":3.1}
B={"id":"B","source":"b.mp4","in":6.27,"out":8.77}
C={"id":"C","source":"a.mp4","in":0,"out":.8}
S={"id":"S","source":"b.mp4","in":1,"out":4,"anchor":"B","offset":-.5,"role":"ambient","volume":.45}
DOC={"clips":[A,B,C],"sounds":[S],"motions":[]}
CAT=json.loads((ROOT/"motion/catalog/layouts.json").read_text())

class Cuts(unittest.TestCase):
    def test_schedule(self):
        before=json.dumps(DOC)
        t=plan.schedule(DOC,FILES,CAT)
        self.assertEqual(t["duration"],5.3)
        self.assertEqual([c["start"] for c in t["clips"]],[0,2,4.5])
        self.assertEqual(t["sounds"][0]["start"],1.5)
        self.assertEqual(json.dumps(DOC),before)
        self.assertEqual(plan.schedule({"clips":[{**B,"speed":2}]},FILES,CAT)["duration"],1.266667)

    def test_invalid(self):
        for patch_ in [{"in":-2},{"out":40},{"in":4},{"id":"B"},{"speed":float("nan")},
                       {"source":"../a.mp4"},{"locks":["other"]},{"volume":True},{"junk":123}]:
            with self.subTest(patch_=patch_),self.assertRaises(ValueError):
                plan.schedule({"clips":[{**A,**patch_},B]},FILES,CAT)
        for patch_ in [{"anchor":"X"},{"offset":-5},{"source":"a.mp4"},{"role":"other"}]:
            with self.assertRaises(ValueError):
                plan.schedule({**DOC,"sounds":[{**S,**patch_}]},FILES,CAT)

    def test_locks(self):
        doc={**DOC,"clips":[A,{**B,"locks":["video","audio","order","motion"]},C]}
        for change in [{"in":1},{"volume":0}]:
            with self.assertRaises(ValueError):plan.protect(doc,{**DOC,"clips":[A,{**B,**change},C]})
        for change in [{"clips":[B,A,C]},{"clips":[A,C]},{"sounds":[]},
                       {"motions":[{"id":"P","from":"A","to":"C"}]}]:
            with self.assertRaises(ValueError):plan.protect(doc,{**DOC,**change})
        plan.protect(doc,DOC)
        plan.protect(doc,{**doc,"clips":[{**A,"out":2},doc["clips"][1],C]})

    def test_events(self):
        first={"id":"P","from":"A","to":"A","layout":"lesson-board",
               "data":{"title":"任务","items":[{"text":"一"},{"text":"二"}]},
               "events":[{"at":"A","action":"focus","index":1}]}
        last={"id":"R","resume":"P","from":"C","to":"C","layout":"lesson-board",
              "events":[{"at":"C","action":"focus","index":2,"offset":.3}]}
        data=plan.schedule({**DOC,"motions":[first,last]},FILES,CAT)["payloads"]
        self.assertEqual(data["R"]["_page_start"],2)
        self.assertEqual(data["R"]["_page_events"][-1],[2.3,"focus",2])
        with self.assertRaises(ValueError):
            plan.schedule({**DOC,"motions":[first,{**last,"events":[{**last["events"][0],"offset":2}]}]},FILES,CAT)

    def test_word_overrides_zero_offset(self):
        words={**FILES,"b.mp4":{**FILES["b.mp4"],"words":[dict(t="核对",start=7.27)]}}
        page=dict(id="P",layout="lesson-board",data={"items":[dict(text="确认")]},
                  events=[dict(at="B",offset=0,action="focus",index=1,word="核对")])
        page={**page,"from":"B","to":"B"}
        res=plan.schedule({**DOC,"motions":[page]},words,CAT)
        self.assertEqual(res["payloads"]["P"]["_page_events"][0][0],1)
        lost=plan.schedule({**DOC,"motions":[page]},FILES,CAT)
        self.assertIn("核对",lost["warnings"][0])

    def test_speech_screen(self):
        screen={**FILES["a.mp4"],"shots":[dict(start=0,end=4,tag="keep",label="导入"),
            dict(start=4,end=24,tag="skip",label="等待"),dict(start=24,end=26,tag="keep",label="处理"),
            dict(start=26,end=32,tag="keep",label="核对")]}
        doc=select.pair(screen,FILES["b.mp4"],[{"source":26,"target":6}])
        t=plan.schedule(doc,FILES,CAT)
        self.assertEqual(t["duration"],12)
        self.assertEqual(t["clips"][-1]["start"],6)
        self.assertTrue(all(c["volume"]==0 for c in t["clips"]))
        self.assertEqual(t["sounds"][0]["source"],"b.mp4")
        with self.assertRaises(ValueError):select.pair(screen,FILES["b.mp4"],[{"source":26,"target":1}])
        with self.assertRaises(ValueError):select.pair(screen,screen,[])

    def test_cut(self):
        suggestions=select.local(FILES,5,"vlog")
        self.assertLessEqual(plan.schedule(suggestions,FILES,CAT)["duration"],5.04)
        updated=select.replace(DOC,["A"],{"clips":[{**C,"id":"X"}]})
        self.assertEqual(updated["clips"][1:],DOC["clips"][1:])
        self.assertEqual(updated["clips"][0]["id"],"A")
        with self.assertRaises(ValueError):select.replace(DOC,["A","C"],{"clips":[]})
        with patch("ai.chat_json",return_value={"cuts":[{"key":"0","why":"交代环境"}]}) as chat:
            proposal=select.story(FILES,10,"vlog","记录下雨",[])
            self.assertEqual(chat.call_args.args[0],"director_plan")
            self.assertEqual(proposal["clips"][0]["note"],"交代环境")
        with patch("ai.chat_json",return_value={"cuts":[{"key":"99"}]}),self.assertRaises(ValueError):
            select.story(FILES,10,"vlog","",[])

    def test_scoped_local_choice(self):
        first=select.local(FILES,0,"vlog")
        old={"clips":[first["clips"][0],{**C,"locks":["video"]}]}
        revised=select.replace(old,[old["clips"][0]["id"]],first,prefer_new=True)
        self.assertEqual(revised["clips"][0]["source"],"b.mp4")
        self.assertEqual(revised["clips"][1],old["clips"][1])
        fixed=select.replace(DOC,["A"],{"clips":[{**C,"id":"Y","in":5,"out":10}]})
        self.assertEqual(plan.schedule(fixed,FILES,CAT)["duration"],5.3)

    def test_skills_and_voice(self):
        from skill_library import select as choose
        import model_routes
        picked={r["id"] for r in choose("tutorial","footage","操作")}
        self.assertTrue({"select-takes","match-audio","screen-actions","recorded-revision","location-sound"}<=picked)
        self.assertIn("vlog-story",{r["id"] for r in choose("vlog","footage","")})
        self.assertIn("source_vision",model_routes.CONFIRM & model_routes.VISION)
        voice={**FILES["b.mp4"],"words":[{"start":1,"t":"导入"},{"start":6,"t":"核对"}]}
        screen={**FILES["a.mp4"],"shots":[{"start":26,"end":31,"label":"核对","tag":"keep"}]}
        self.assertEqual(select.suggest(screen,voice),[{"source":26,"target":6}])
        self.assertEqual(select.align_words(voice,[{"text":"导入检查"}])[0]["heard"],"核对")

    def test_director(self):
        import cut_director
        sample={"pages":[{"title":"两个动作","items":[{"text":"导入"},{"text":"核对"}],
                          "steps":[{"clip":1,"item":1,"mode":"full"},{"clip":3,"item":2,"mode":"overlay"}]}],
                "notes":[{"clip":2,"why":"保留雨声","voice":"下雨了"}]}
        with patch("ai.chat_json",return_value=sample) as chat:
            doc=cut_director.arrange(DOC,FILES,CAT,"tutorial","从头讲",[])
        self.assertEqual(chat.call_args.args[0],"director")
        self.assertEqual(doc["motions"][1]["resume"],doc["motions"][0]["id"])
        self.assertEqual(doc["clips"][1]["voice"],"下雨了")
        plan.schedule(doc,FILES,CAT)
        with patch("ai.chat_json",return_value={"notes":[{"clip":6}]}),self.assertRaises(ValueError):
            cut_director.arrange(DOC,FILES,CAT,"tutorial","",[])

    def test_store(self):
        with tempfile.TemporaryDirectory() as root,patch.object(P,"PROJECTS",Path(root)),patch.object(bank,"view",return_value=FILES):
            pid=P.create("周末",mode="footage",video_type="vlog")
            def call(body):return app.handle(P,pid,body)
            view=call({"act":"view"})
            req={"act":"save","plan":DOC,"revision":view["revision"]}
            v2=call(req)
            self.assertEqual(v2["plan"],DOC)
            with self.assertRaises(ValueError):call(req)
            v3=call({"act":"undo","revision":v2["revision"]})
            self.assertFalse(v3["plan"]["clips"])
            self.assertEqual(call({"act":"redo","revision":v3["revision"]})["plan"],DOC)
            with self.assertRaises(ValueError):call({"act":"story"})
            with self.assertRaises(ValueError):app.handle(P,"..",{"act":"view"})
            self.assertFalse((P.pdir(pid)/"script.json").exists())

if __name__=="__main__":
    unittest.main()
