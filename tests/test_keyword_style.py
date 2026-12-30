"""Removing a highlight is scoped to the selected line and its matching source script."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in ("workbench","engine","motion/tools")]
import pipeline as P
import track_engine as tracks
import caption_flow


class KeywordStyle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(patch.object(P,"PROJECTS",self.root/"projects"))
        self.draft = self.root/"scripts"/"linked"/"script.json"
        self.draft.parent.mkdir(parents=True)
        folder = self.root/"projects"/"demo"
        (folder/"work").mkdir(parents=True)
        self.script = folder/"script.json"
        self.cap = folder/"work"/"captions.json"
        self.lines = [{"id":"L1","text":"先看原句","keywords":["原句","先看"],"marks":["原句"],
                       "kw_fx":{"原句":{"huazi":"重点"},"先看":{"anim_in":"出现"}},
                       "visual":{"type":"aroll","keywords":["原句"]}},
                      {"id":"L2","text":"再读原句","keywords":["原句"]}]
        P.jsave(self.script,{"lines":self.lines})
        P.jsave(self.draft,{"lines":[{**self.lines[0],"sfx":["手选"]},self.lines[1]]})
        P.jsave(self.cap,{"captions":[{"text":"先看原句","start":0,"end":2}]})
        P.save("demo",{"id":"demo","mode":"talking","aspect":"9x16","script":"script.json","script_src":"scripts/linked/script.json"})
        self.body = {"act":"remove_keyword","id":"L1","word":"原句","revision":tracks.view(P,"demo")["revision"]}

    def test_remove_only_style(self):
        old = self.cap.read_bytes()
        self.assertTrue(tracks.update(P,"demo",self.body)["synced"])
        for path in (self.script,self.draft):
            first,second = P.jload(path)["lines"]
            self.assertEqual(first["text"],"先看原句")
            self.assertEqual(first["keywords"],["先看"])
            self.assertNotIn("原句",first.get("marks",[]))
            self.assertNotIn("原句",first["visual"].get("keywords",[]))
            self.assertEqual(first["kw_fx"],{"先看":{"anim_in":"出现"}})
            self.assertEqual(second,self.lines[1])
        self.assertEqual(P.jload(self.draft)["lines"][0]["sfx"],["手选"])
        self.assertEqual(self.cap.read_bytes(),old)
        with self.assertRaises(ValueError):
            tracks.update(P,"demo",self.body)

    def test_no_overwrite_different_text(self):
        P.jsave(self.draft,{"lines":[{**self.lines[0],"text":"原稿已改"}]})
        old = self.draft.read_bytes()
        for word in ("", {}, "无此样式"):
            with self.assertRaises(ValueError):
                tracks.update(P,"demo",{**self.body,"word":word})
        self.assertFalse(tracks.update(P,"demo",self.body)["synced"])
        self.assertEqual(self.draft.read_bytes(),old)

    def apply(self, track, scope, fx, **opts):
        return tracks.update(P,"demo", {**self.body,"act":"text_fx","track":track,"scope":scope,
                             "index":0,"revision":tracks.view(P,"demo")["revision"],"value":fx,**opts})

    def test_keyword_batch_only_changes_marked_words(self):
        fx = {"anim_in":"弹入","anim_loop":"摇摆","anim_out":"渐隐"}
        old = self.cap.read_bytes()
        current = P.load("demo")
        self.assertEqual(self.apply("kw","all",fx)["count"],3)
        for file in (self.script,self.draft):
            a,b = P.jload(file)["lines"]
            self.assertEqual(a["kw_fx"],{"原句":fx,"先看":fx})
            self.assertEqual(b["kw_fx"],{"原句":fx})
        self.assertEqual(P.jload(self.draft)["lines"][0]["sfx"],["手选"])
        self.apply("kw","one",{})
        self.assertEqual(P.jload(self.script)["lines"][0]["kw_fx"],{"先看":fx})
        self.apply("kw","all",{})
        self.assertNotIn("kw_fx",P.jload(self.script)["lines"][1])
        self.assertEqual(P.jload(self.script)["lines"][0]["marks"],["原句"])
        self.assertEqual(self.cap.read_bytes(),old)
        self.assertEqual(P.load("demo"),current)

    def test_clip_then_track_resets_only_its_own_overrides(self):
        import caption_effects as fx
        rows = [{"start":i,"end":i+1,"text":str(i)} for i in range(132)]
        P.jsave(self.cap,{"captions":rows})
        P.jsave(self.cap.with_name("captions_bi.json"),{"langs":{"English":{"items":[
            {"src":str(i),"text":"word"+str(i)} for i in range(132)]}}})
        P.save("demo",{**P.load("demo"),"caption_style":{"size":10,"anim_in":"卡拉OK","bubble":"框"},
                       "bilingual":{"enabled":True,"style":{"color":"#123456","anim_in":"渐显"}}})
        old = [f.read_bytes() for f in (self.script,self.cap,self.draft)]
        self.apply("cap2","one",{"anim_loop":"摆动"})
        bi = P.load("demo")["bilingual"]
        self.apply("cap","one",{"huazi":"星","anim_in":"弹入"})
        cap = P._caption_style(P.load("demo"),None,{})
        self.assertEqual(fx.for_segment(cap,rows[0])["huazi"],"星")
        self.assertFalse(fx.for_segment(cap,rows[0])["karaoke"])
        self.assertTrue(fx.for_segment(cap,rows[1])["karaoke"])
        self.assertTrue(fx.for_segment(cap,{**rows[0],"text":"已重剪"})["karaoke"])
        self.assertEqual(self.apply("cap","all",{"anim_loop":"轻晃","anim_out":"渐隐"})["count"],132)
        cap = P._caption_style(P.load("demo"),None,{})
        for row in rows:
            style = fx.for_segment(cap,row)
            self.assertFalse(style.get("huazi") or style.get("anim_in") or style.get("karaoke"))
            self.assertEqual((style["anim_loop"],style["anim_out"]),("轻晃","渐隐"))
            self.assertEqual((style["size"],style["bubble"]),(10,"框"))
        self.assertEqual(P.load("demo")["bilingual"],bi)
        tl = {"captions":cap}
        P._apply_bilingual_to_tl(tl,"demo",P.load("demo"))
        self.assertEqual(fx.for_segment(tl["captions_bi"],{**rows[0],"text":"word0"})["anim_loop"],"摆动")
        self.apply("cap2","all",{"anim_in":"弹入"})
        P._apply_bilingual_to_tl(tl,"demo",P.load("demo"))
        self.assertEqual(tl["captions_bi"]["anim_in"],"弹入")
        self.assertEqual(tl["captions_bi"]["color"],"#123456")
        self.assertFalse(tl["captions_bi"].get("clip_fx"))
        self.assertEqual(cap,P._caption_style(P.load("demo"),None,{}))
        self.assertEqual(old,[f.read_bytes() for f in (self.script,self.cap,self.draft)])
        self.assertEqual(P.status("demo")["stages"]["timeline"]["state"],"todo")

    def test_invalid_or_stale_effect_request_does_not_write(self):
        old = self.script.read_bytes()
        rev = tracks.view(P,"demo")["revision"]
        P.jsave(self.cap,{"captions":[{"text":"变更","start":0,"end":1}]})
        for track,scope,value,opts in [("cap","all",{},{"revision":rev}),("cap","one",{},{"index":-1}),
                ("cap2","all",{},{}),("cap","all",{"anim_in":5},{}),("kw","one",{},{"word":"未知"}),
                ("camfx","all",{},{}),("kw","all",{"text":"覆盖"},{}),("cap","both",{},{}),
                ("cap","one",{"huazi":"x"*201},{}),("kw","one",None,{})]:
            with self.subTest(track=track,scope=scope,value=value), self.assertRaises(ValueError):
                self.apply(track,scope,value,**opts)
        self.assertEqual(self.script.read_bytes(),old)
        self.assertNotIn("caption_style",P.load("demo"))

    def test_missing_or_changed_source_is_never_relinked(self):
        P.save("demo",{**P.load("demo"),"script_src":"scripts/missing/script.json"})
        old = self.draft.read_bytes()
        self.assertFalse(self.apply("kw","all",{"anim_in":"弹入"})["synced"])
        self.assertEqual(self.draft.read_bytes(),old)
        self.assertEqual(P.load("demo")["script_src"],"scripts/missing/script.json")

    def test_three_animations_fit_short_caption_and_keyword(self):
        import compile as compiler
        for duration in (220000,2000000):
            for loop in ("VHS","上弧"):
                cap = {"anim_in":"渐显","anim_loop":loop,"anim_out":"渐隐"}
                tr = compiler.TR(0,duration)
                caption = compiler.PK.caption_segment("原句",tr,cap,(1080,1920))
                title = compiler.PK.style_title(compiler.d.TextSegment("原句",tr),cap)
                for segment in (caption,title):
                    rows = segment.animations_instance.export_json()["animations"]
                    entries = {r["type"]:r for r in rows}
                    self.assertEqual(set(entries),{"in","loop","out"})
                    self.assertTrue(all(r["duration"]>0 for r in rows))
                    self.assertEqual(entries["in"]["duration"],entries["loop"]["start"])
                    self.assertEqual(entries["loop"]["start"]+entries["loop"]["duration"],entries["out"]["start"])
                    self.assertEqual(entries["out"]["start"]+entries["out"]["duration"],duration)

    def test_same_text_in_another_sentence_stays_highlighted(self):
        cap = {"keyword_list":["原句"],"keyword_ranges":[[0,2,[]],[2,4,["原句"]]]}
        first = {"start":.1,"end":2.05,"text":"原句"}
        second = {"start":2.1,"end":3.9,"text":"原句"}
        self.assertEqual(caption_flow.keywords_for(cap,first),[])
        self.assertEqual(caption_flow.keywords_for(cap,second),["原句"])
        self.assertEqual(caption_flow.keywords_for({**cap,"keyword_list":[]},second),[])
        self.assertEqual(caption_flow.keywords_for({"keyword_list":["原句"]},first),["原句"])


if __name__=="__main__":
    unittest.main()
