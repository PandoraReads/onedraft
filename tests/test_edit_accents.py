import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/s) for s in ("engine","workbench")]
import pyJianYingDraft as jy
import pipeline as P
import writer
import edit_accents as A
import jy_meta


class Accents(unittest.TestCase):
    def test_database_only_download(self):
        import sqlite3
        db=sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("create table effect(effect_type, effect_id, title, md5, is_vip, third_resource_id)")
        db.execute("insert into effect values(8,?,?,?,?,?)",("12","描边","a"*32,1,"123"))
        rows=jy_meta.person_rows(db)
        self.assertEqual(rows["12"]["md5"],"a"*32)
        self.assertTrue(rows["12"]["vip"])
        self.assertEqual(rows["12"]["res"],"123")
        db.execute("drop table effect")
        self.assertEqual(jy_meta.person_rows(db),{})

    def test_cached_only_and_reuse(self):
        root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        item={"id":"123","md5":"a"*32,"title":"测试描边","vip":True}
        f=root/item["id"]/item["md5"]
        f.mkdir(parents=True)
        with patch.object(jy_meta,"EFFECT_CACHE",str(root)):
            self.assertFalse(jy_meta.downloaded(item))
            (f/"config.json").write_text("{}")
            self.assertTrue(jy_meta.downloaded(item))
            self.assertFalse(jy_meta.downloaded({**item,"id":"../"}))
            self.assertEqual(jy_meta.merge_people([item],[{"id":"123","title":"测试描边"}]),[item])
            self.assertEqual(jy_meta.merge_people([item],[]),[item])
            with patch.object(jy_meta,"_CAT",{"人物特效":[{**item,"id":"124"},item]}):
                self.assertEqual(jy_meta.find("人物特效","测试描边"),item)
        self.assertEqual(set(A.LOCAL),{"灵感闪光","疑问跳点"})
        legacy=A.compose({"effects":[{"name":"手绘强调线","start":0,"end":1}],"canvas":"16x9"},root,str)
        self.assertFalse(legacy.get("effects"))

    def test_transitions(self):
        self.assertGreaterEqual(len(set(A.TRANSITIONS)),30)
        for name in A.TRANSITIONS:
            self.assertFalse(jy.TransitionType[name].value.is_vip)
            self.assertIn(name,writer.assets("转场"))

    def test_catalog_and_director(self):
        with patch.object(writer.D,"downloaded_assets",return_value=[]):
            for name in A.LOCAL:
                self.assertIn(name,writer.fx_for_director())
                self.assertNotIn(name,writer.fx_for_director(None,"tts"))
        lines=[{"id":str(i),"aroll_fx":"手绘描边","visual":{"type":"aroll"},"text":s}
               for i,s in enumerate(["你好","请注意","为什么","我发现了"])]
        doc={"lines":lines}
        result=A.diversify(doc,["手绘描边"])
        self.assertEqual(len(set(x["aroll_fx"] for x in result["lines"])),3)
        self.assertEqual({x["aroll_fx"] for x in doc["lines"]},{"手绘描边"})
        self.assertEqual(A.diversify(doc,[],{"手绘描边"}),doc)
        self.assertEqual(A.diversify({**doc,"record_mode":"tts"},[] )["lines"],lines)

    def test_varied_auto(self):
        cand=[{"id":str(i),"text":s,"t0":i*14,"t1":i*14+3,"has":False}
              for i,s in enumerate(["为什么","没有变化","我发现","再想一下"])]
        tl={"_fxcand":cand}
        P.auto_aroll_fx(tl,{"aroll_fx":{"varied":True,"max":4}},{"mode":"talking"})
        self.assertEqual({x["name"] for x in tl["effects"]},{"灵感闪光","疑问跳点"})
        for blocked in ({"aroll_fx_off":True},{"mode":"tts"}):
            tl={"_fxcand":cand}
            P.auto_aroll_fx(tl,{"aroll_fx":{"varied":True}},blocked)
            self.assertNotIn("effects",tl)
        tl={"_fxcand":[{**cand[0],"has":True},*cand[1:]]}
        P.auto_aroll_fx(tl,{"aroll_fx":{"max":2}},{"mode":"talking"})
        self.assertNotIn("effects",tl)

    def test_mixed_mode_and_camera_visibility(self):
        manual={"start":0,"end":3,"name":"手绘描边"}
        tl={"_fxcand":[{"id":str(i),"text":v,"t0":i*17,"t1":i*17+3,"has":not i}
                       for i,v in enumerate(["强调","为什么","原来"])],"effects":[manual]}
        P.auto_aroll_fx(tl,{"aroll_fx":{"varied":True}},{"mode":"talking"})
        self.assertEqual([x["name"] for x in tl["effects"]],["手绘描边","疑问跳点","灵感闪光"])
        covered={**tl,"duration":40,"canvas":"9x16","aroll":{"pip_spans":[[17,18]]},
                 "overlays":[{"track":"录屏","start":34,"end":36}]}
        with patch.object(A,"render",side_effect=AssertionError("小窗或录屏不应被全画面强调遮挡")):
            out=A.compose(covered,None,str)
        self.assertEqual(out["effects"],[manual])
        self.assertEqual(out["overlays"],covered["overlays"])

    def test_preview_and_mute(self):
        root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(P,"PROJECTS",root))
        folder=root/"sample"
        work=folder/"work"
        raw=folder/"raw"
        work.mkdir(parents=True)
        raw.mkdir()
        P.sh(["ffmpeg","-v","error","-f","lavfi","-i","color=c=black:s=180x320:r=30",
              "-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t","3","-c:v","libx264","-c:a","aac",str(raw/"p.mp4")])
        settings={"id":"sample","script":"script.json","aroll":"p.mp4","title":"口播强调",
                  "mode":"talking","packaging":"od-explain","aspect":"9x16","style_custom":False}
        P.jsave(folder/"project.json",settings)
        P.jsave(folder/"script.json",{"lines":[{"id":"L1","text":"请注意","visual":{"type":"aroll"},
                                                "aroll_fx":{"name":"灵感闪光","dur":1.2}}]})
        P.jsave(work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":2}]})
        P.jsave(work/"align.json",[{"id":"L1","start":0,"end":1.8,"span_end":2}])
        P.jsave(work/"captions.json",{"captions":[]})
        P.jsave(work/"transcript_cut.json",{"segments":[]})
        P.stage_timeline("sample",{"log":[]})
        self.assertEqual(P.jload(work/"timeline.json")["overlays"][-1]["accent"],"灵感闪光")
        P.stage_preview("sample",{"log":[]})
        def peak(t):
            return max(subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(work/"preview.mp4"),
                                                 "-vf","scale=180:320","-frames:v","1","-f","rawvideo","-pix_fmt","gray","-"]))
        self.assertGreater(peak(.4),peak(1.5)+60)
        P.jsave(folder/"project.json",{**settings,"track_mutes":["pfx"]})
        P.stage_timeline("sample",{"log":[]})
        self.assertFalse(any(o.get("accent") for o in P.jload(work/"timeline.json")["overlays"]))

    def test_render_and_actual_draft(self):
        import compile as compiler
        root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        src=root/"presenter.mp4"
        subprocess.check_call(["ffmpeg","-v","error","-f","lavfi","-i","color=0x203870:s=160x90:d=12:r=30","-c:v","libx264",str(src)])
        ar={"src":str(src),"cuts":[{"src_start":0,"src_end":12}],"audio_prep":False}
        tl={"duration":12,"canvas":"16x9","aroll":ar,"transitions":[{"at":3,"name":"圆形遮罩"}],
            "effects":[{"start":i*1.5,"end":i*1.5+1.25,"name":name} for i,name in enumerate(A.LOCAL)]}
        out=A.compose(tl,root,str)
        self.assertEqual(len(out["overlays"]),2)
        self.assertFalse(out.get("effects"))
        self.assertEqual(A.compose(tl,root,str),out)
        for o in out["overlays"]:
            self.assertLessEqual(o["end"]-o["start"],1)
            self.assertEqual(o["blend"],"alpha")
            self.assertGreater(Path(o["src"]).stat().st_size,500)
            data=subprocess.check_output(["ffmpeg","-v","error","-ss","0.3","-i",o["src"],"-vf","alphaextract,scale=160:90","-frames:v","1","-f","rawvideo","-pix_fmt","gray","-"])
            self.assertGreater(max(data),60)
            self.assertLess(data[45*160+80],15)
        with patch.object(compiler,"DRAFTS",str(root)):
            name=compiler.compile_timeline(out,name="accents")
        draft=P.jload(root/name/"draft_content.json")
        self.assertEqual(len(next(t for t in draft["tracks"] if t["name"]=="人物强调")["segments"]),2)
        self.assertEqual(len(draft["materials"]["transitions"]),1)
        self.assertEqual(len(tl["effects"]),2)


if __name__=="__main__":
    unittest.main()
