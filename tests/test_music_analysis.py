"""Local-only tests. No music files or services required."""
import os
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"), str(ROOT/"engine")]
import music_map as mm
import music_director as md
import rhythm


class Music(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, ONEDRAFT_HOME=temp.name)
        env.start()
        self.addCleanup(env.stop)
        self.path = self.root/"click.wav"
        # Test transients change bandwidth and amplitude every eight seconds.
        noise = np.random.default_rng(1).standard_normal(800)
        def burst(i):
            decay = np.exp(-np.arange(800)/180)
            gain = 7500 if 16 <= i < 32 else 2200
            return np.pad(noise*decay*gain*(1 if i%4 else 1.4),(800,2400))
        with wave.open(str(self.path),"wb") as f:
            f.setparams((1,2,8000,0,"NONE","NONE"))
            f.writeframes(np.concatenate([burst(i) for i in range(48)]).astype("<i2").tobytes())

    def test_cache_model_and_sections(self):
        a = mm.analyze(self.path)
        self.assertGreater(len(a["beats"]),30)
        self.assertAlmostEqual(a["bpm"],120,delta=5)
        self.assertTrue(set(a["downbeats"]) <= set(a["beats"]))
        self.assertGreaterEqual(len(a["sections"]),3)
        self.assertEqual(a["sections"][0]["start"],0)
        self.assertEqual(a["sections"][-1]["end"],24)
        with patch.object(mm,"extract",side_effect=AssertionError):
            self.assertEqual(mm.analyze(self.path),a)
        with patch.object(mm,"extract",wraps=mm.extract) as spy:
            mm.analyze(self.path,force=True)
            self.assertEqual(spy.call_count,1)
        self.assertGreater(mm.manage({"act":"status"})["cache"],0)
        self.assertFalse(mm.manage({"act":"disable"})["enabled"])
        self.assertEqual(mm.analyze(self.path)["engine"],"DSP")
        self.assertEqual(mm.manage({"act":"clear"})["cache"],0)
        self.assertTrue(mm.manage({"act":"enable"})["enabled"])
        with self.assertRaises(ValueError):
            mm.manage({"act":"shell"})

    def test_mapping_and_brief(self):
        a = mm.analyze(self.path)
        m = mm.window(a,30,2,True)
        self.assertTrue(all(0<=v<30 for v in m["beats"]))
        self.assertTrue(any(v>24 for v in m["beats"]))
        self.assertEqual(m["sections"][-1]["end"],30)
        self.assertIn("节奏",md.brief(m))
        with patch("audio_lib.lookup",return_value=("","",self.path)):
            c = rhythm.project_clock({"bgm":"a","pace":"music"},30,[])
            self.assertTrue(c["sections"])
            self.assertEqual(c["bpm"],m["bpm"])
            self.assertFalse(rhythm.project_clock({"bgm":"a","pace":"music","bgm_volume":0},30,[])["beats"])

    def test_pick(self):
        base = mm.analyze(self.path)
        fast = {**base,"bpm":144,"energy":.9}
        slow = {**base,"bpm":75,"energy":.2}
        tracks = [("calm",slow),("fast",fast)]
        self.assertEqual(md.choose(tracks,"轻柔舒缓","tutorial",20)[0],"calm")
        self.assertEqual(md.choose(tracks,"活力动感","vlog",22)[0],"fast")
        self.assertFalse(md.choose([],"","",20))
        self.assertFalse(md.wants({"pace":"natural"},"剪辑"))
        self.assertFalse(md.wants({"pace":"music"},"不要配乐"))

    def test_visual(self):
        row = {"tag":"keep","start":0,"end":6,"label":"空镜","peak":3,"activity":.9}
        files = {name:{"name":name,"audio":False,"kind":"video","shots":[{**row,"activity":score}]}
                 for name,score in (("run",.9),("rest",.05))}
        music = {"sections":[{"start":0,"end":3,"energy":.1},{"start":3,"end":6,"energy":.95}],
                 "beats":[1,2,3,4,5],"accents":[4],"downbeats":[3]}
        result = md.montage(files,6,music)
        self.assertEqual([r["source"] for r in result["clips"]],["rest","run"])
        self.assertAlmostEqual(result["clips"][1]["in"],2,places=2)
        self.assertFalse(md.montage({"talk":{**files["run"],"audio":True}},6,music))
        self.assertIsNone(md.montage(files,0,music))

    def test_library_and_project(self):
        from test_cut_delivery import P
        import audio_lib
        item = {"name":"BGM","id":"custom-id","file":"test.wav","sub":"music"}
        p = {"pace":"music","mode":"talking","bgm":"BGM"}
        req = {"mode":"talking","text":"放松","duration":23,"kind":"vlog"}
        with patch.object(md,"library",return_value=[item]),patch.object(audio_lib,"lookup",return_value=("","",str(self.path))),patch.object(P,"PROJECTS",self.root/"projects"):
            pid = P.create("demo")
            P.save(pid,{**P.load(pid),**p})
            self.assertEqual(md.studio_project(p,req)["bgm"],"BGM")
            self.assertFalse(md.studio_project(p,{**req,"text":"不要背景音乐"})["bgm"])
            self.assertIn("节奏",md.studio_brief(p,req))
            self.assertFalse(md.studio_brief({**p,"track_mutes":["aud"]},req))
            self.assertTrue(md.handle(P,{"act":"status"})["bytes"])
            self.assertTrue(md.handle(P,{"act":"library","id":"custom-id"})["bpm"])
            base = {"pid":pid,"duration":10}
            self.assertEqual(md.handle(P,{**base,"act":"pick"})["name"],"BGM")
            self.assertTrue(md.handle(P,{**base,"act":"reanalyze"})["beats"])
            with self.assertRaises(ValueError):
                md.handle(P,{**base,"act":"map","duration":float("nan")})
            with self.assertRaises(ValueError):
                md.handle(P,{"act":"library","id":"../../unknown"})
            with self.assertRaises(ValueError):
                md.handle(P,{"act":"map","pid":"..","duration":1})

    def test_agent_to_delivery(self):
        import studio
        from test_cut_delivery import assembly,P,compiler
        import production
        import cut_index
        import subprocess
        with patch.object(P,"PROJECTS",self.root/"projects"),patch.object(compiler,"DRAFTS",str(self.root)):
            pid = P.create("source",mode="footage",video_type="vlog")
            src = P.pdir(pid)/"raw"
            (src/"BGM.wav").write_bytes(self.path.read_bytes())
            for i,pattern in enumerate(("testsrc2","color=c=blue")):
                cmd = pattern+(":" if "=" in pattern else "=")+"size=320x180:rate=30:duration=4"
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",cmd,"-c:v","libx264",str(src/f"take{i}.mp4")],check=True)
            req = studio.plan({"text":"只用本地素材，跟着音乐剪成 6 秒 Vlog","mode":"footage","pid":pid})
            self.assertTrue(req["auto_music"])
            f = {"title":"music test","studio":{**req,"source":""},"pid":"","id":"test","warn":[]}
            for step in ("project","attach","assembly"):
                production.run(f,{},step)
            out = f["pid"]
            plan = assembly.read(P,out)["plan"]
            self.assertTrue(plan["sounds"])
            files = cut_index.view(P,out)
            self.assertTrue(any("activity" in shot for file in files.values() for shot in file["shots"]))
            self.assertFalse(md.pool_music(P,out,P.load(out),files,{"music":"off"}))
            self.assertEqual(md.pool_music(P,out,P.load(out),files,{"music":"BGM.wav"})[0],"BGM.wav")
            with self.assertRaises(ValueError):
                md.pool_music(P,out,P.load(out),files,{"music":"oops"})
            clock = md.handle(P,{"pid":out,"act":"map","duration":6,"footage":True})
            self.assertTrue(clock["sections"])
            state = assembly.handle(P,out,{"act":"view"})
            preview = assembly.handle(P,out,{"act":"preview","revision":state["revision"]})
            self.assertTrue(preview["ready"])
            tl = P.jload(P.W(out)/"footage"/"timeline.json")
            self.assertEqual(clock["beats"],tl["rhythm"]["beats"])
            self.assertEqual(tl["duration"],6)
            draft = compiler.compile_timeline(tl,name="music")
            tracks = P.jload(self.root/draft/"draft_content.json")["tracks"]
            self.assertTrue(any(t["type"]=="audio" and t["segments"] for t in tracks))

    def test_neural_and_empty(self):
        if not mm.available():
            self.skipTest("ONNX Runtime is optional")
        signal = np.zeros(48000,dtype="<i2")
        signal[800::4000] = 26000
        with wave.open(str(self.path),"wb") as f:
            f.setparams((1,2,8000,0,"NONE",""))
            f.writeframes(signal.tobytes())
        data = mm.analyze(self.path)
        self.assertEqual(data["engine"],"Beat This! small0")
        self.assertIn(3.1,data["beats"])
        with wave.open(str(self.path),"wb") as f:
            f.setparams((1,2,8000,0,"NONE",""))
            f.writeframes(bytes(96000))
        self.assertFalse(mm.analyze(self.path,True)["beats"])
        self.assertFalse(md.analyze(self.root/"not-here"))

if __name__=="__main__":
    unittest.main()
