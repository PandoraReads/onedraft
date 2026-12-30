import sys
from pathlib import Path
import unittest
from unittest.mock import patch
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/s) for s in ("workbench","engine")]
import presenter_clearance as C
import transition_plan as T
import pipeline as P
import skill_library as skills


class Safety(unittest.TestCase):
    def test_title_repositions_both_presenter_tracks(self):
        cfg={"corner":"tr","size_px":320}
        tl={"aroll":{"pip":cfg,"pip_spans":[[0,5]]},"duration":12,
            "titles":[{"start":a,"end":b,"text":"标题","y":150} for a,b in [(1,2),(2.2,3),(6,8)]],
            "overlays":[{"start":5,"end":11,"source_start":2,"presenter":cfg,"window":{}}]}
        out=C.plan(tl,(1920,1080),False,None,[])
        spans=out["aroll"]["pip_spans"]
        self.assertEqual([x[:2] for x in spans],[[0,1],[1,3],[3,5]])
        self.assertEqual([x[2]["corner"] for x in spans],["tr","br","tr"])
        extra=out["overlays"]
        self.assertEqual([x["presenter"]["corner"] for x in extra],["tr","br","tr"])
        self.assertEqual([x["source_start"] for x in extra],[2,3,5])
        self.assertEqual(tl["aroll"]["pip_spans"],[[0,5]])
        self.assertEqual(cfg["corner"],"tr")

    def test_real_draft_title_timing(self):
        import tempfile,subprocess
        import compile as compiler
        root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        src=root/"demo.mp4"
        subprocess.check_call(["ffmpeg","-v","error","-f","lavfi","-i","color=0x203870:s=160x90:d=6:r=30","-c:v","libx264",str(src)])
        cfg={"corner":"tr","size_px":280,"border_px":4,"anim_in":"pop","in_ms":230,"anim_out":"fade","out_ms":120}
        tl={"canvas":"16x9","duration":6,"aroll":{"src":str(src),"audio_prep":False,"pip":cfg,"pip_spans":[[0,6]]},
            "titles":[{"start":1,"end":3,"text":"标题","y":150}],
            "transitions":[{"at":2,"name":"叠化"},{"at":4,"name":"叠化"}]}
        view=C.plan(tl,(1920,1080),False,None,[])
        with patch.object(compiler,"DRAFTS",str(root)):
            name=compiler.compile_timeline(view,name="avoid")
        doc=P.jload(root/name/"draft_content.json")
        self.assertEqual(len(doc["materials"]["transitions"]),1)
        tk={t["name"]:t["segments"] for t in doc["tracks"]}
        self.assertEqual(len(tk["标题"]),1)
        clips=tk["口播小窗"]
        for x in clips:
            start=x["target_timerange"]["start"]/1e6
            self.assertEqual(x["clip"]["transform"]["y"]<0,1<=start<3)
            self.assertEqual(x["target_timerange"]["start"],x["source_timerange"]["start"])
        self.assertGreaterEqual(len(clips),3)

    def test_face_bridge(self):
        from face_samples import detect
        with patch("face_samples.sys.platform","darwin"),patch("face_samples.subprocess.run") as run:
            run.return_value.stdout="[[[0.15,0.20,0.4,0.6]]]"
            self.assertEqual(len(detect(__file__,[.6],.75)[0]),1)
            run.return_value.stdout="[]"
            self.assertFalse(detect(__file__,[1]))
            run.side_effect=OSError("Vision not available")
            self.assertFalse(detect(__file__,[1]))
        self.assertFalse(detect(None,[]))

    def test_face_or_window(self):
        tl={"aroll":{"pip_spans":[[1,3,{"corner":"tc","size_px":480}]]},"duration":4,
            "titles":[{"text":"核心判断","preset":"重点词","kw":True,"start":0,"end":2,"y":760}]}
        with patch.object(C,"detect",side_effect=lambda f,ts,aspect:[[[.25,.28,.76,.55]] for _ in ts]):
            out=C.plan(tl,(1080,1920),True,"speaker", [{"src_start":10,"src_end":14}])
        self.assertNotEqual(out["titles"][0]["y"],760)
        self.assertEqual(tl["titles"][0]["y"],760)
        self.assertTrue(out["titles"][0]["y"]>1080)
        self.assertTrue(all(not C.intersects(out["titles"][0]["bounds"],r) for a,b,r in out["presenter_zones"] if a<2))
        self.assertEqual(C.source_time([{"src_start":10,"src_end":12,"speed":2},{"src_start":17,"src_end":20}],1.5),17.5)

    def test_avoid_pip_and_auto_sticker(self):
        tl={"duration":5,"aroll":{"pip_spans":[[1,2,{"corner":"tr"}],[2,3,{"corner":"tl"}]]},
            "overlays":[{"presenter":{},"window":{"x":1300,"y":500,"w":580,"h":500},"start":3,"end":5}]}
        view=C.plan(tl,(1920,1080),False,None,[])
        self.assertEqual(len(view["presenter_zones"]),3)
        self.assertNotEqual(C.sticker(view,1.2,2.2,(.52,.42),.55)[:2],(.52,.42))
        self.assertIsNone(C.sticker({"presenter_zones":[[0,5,[0,0,1,1]]]},0,2,(.52,.42),.55))
        self.assertEqual(C.sticker({},0,2,(.52,.42),.55),(.52,.42,.55))

    def test_fallback(self):
        tl={"aroll":{},"duration":4,"titles":[{"start":1,"end":3,"text":"重点","kw":True,"y":400}]}
        with patch.object(C,"detect",return_value=[]):
            view=C.plan(tl,(1920,1080),True,None,[])
        self.assertNotEqual(view["titles"][0]["y"],400)
        self.assertEqual(C.plan(tl,(1920,1080),False,None,[])["titles"],tl["titles"])


class Transitions(unittest.TestCase):
    def test_duration_type_and_unique(self):
        lines=[{"id":str(i),"text":"镜头","chapter":i+1,"transition":"翻页"} for i in range(6)]
        doc={"lines":lines,"target_duration":"5分钟","edit_design":{"key_line":"2","plain_lines":["3"]}}
        short=T.script({**doc,"target_duration":"90秒"},"vlog")
        self.assertFalse(any(l.get("transition") for l in short["lines"]))
        long=T.script(doc,"tutorial")
        self.assertFalse(any(long["lines"][i].get("transition") for i in (0,2,3)))
        self.assertEqual([l["transition"] for l in lines],["翻页"]*6)
        names=[T.name(l["transition"]) for l in long["lines"] if l.get("transition")]
        self.assertGreaterEqual(len(names),2)
        self.assertEqual(len(names),len(set(names)))
        self.assertIn("转场",skills.prompt(skills.select("vlog","footage","旅行"),"compose"))

    def test_real_timeline(self):
        def apply(duration,sc,settings=None):
            tl={"duration":duration,"captions":{},"titles":[],"aroll":{},"sfx_auto":{},"sfx":[],"overlays":[],
                "_ltrs":[{"at":60,"name":"翻页","why":"导演稿 L1"},{"at":120,"name":"翻页","why":"导演稿 L2"}]}
            P.apply_packaging(tl,{"packaging":"od-story","mode":"screencast","pkg_over":settings or {}},
                              {"lines":[]},[(1,0),(1,30),(2,60),(3,120),(4,180)],sc)
            return tl.get("transitions",[])
        self.assertFalse(apply(85,False))
        long=apply(260,True)
        self.assertEqual([x["at"] for x in long],[60,120,180])
        self.assertEqual(len({x["name"] for x in long}),3)
        self.assertFalse(apply(260,True,{"chapter":{"transition":""}}))

    def test_scoped_director_edit(self):
        lines=[{"id":k,"transition":"叠化"} for k in ("1","2","3")]
        doc={"lines":lines,"target_duration":"4分钟"}
        out=T.script(doc,"vlog",{"2"})
        self.assertEqual(out["lines"][2],lines[2])
        self.assertNotEqual(T.name(out["lines"][1]["transition"]),"叠化")
        with self.assertRaises(ValueError):
            T.check_manual(lines,"3","叠化")
        manual=[{"at":20,"name":"向左擦除","manual":True,"why":"导演稿 L2"}]
        self.assertEqual(len(T.timeline({},doc,{"duration":52},[],{},manual,False)),1)

    def test_footage(self):
        clips=[{"start":i*50,"end":(i+1)*50,"source":f"{i}.mp4","basis":"scene"} for i in range(6)]
        tr=T.footage({"video_type":"vlog"},clips,300)
        self.assertGreater(len(tr),1)
        self.assertEqual(len(tr),len({x["name"] for x in tr}))
        self.assertFalse(T.footage({},clips[:1],50))
        self.assertFalse(T.footage({},[{**x,"source":"same"} for x in clips],300))


if __name__=="__main__":
    unittest.main()
