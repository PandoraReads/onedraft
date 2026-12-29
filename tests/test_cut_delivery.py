"""Real media, isolated project, source audio crossing cuts, preview and Jianying draft."""
from pathlib import Path
import json
import sys
import tempfile
import subprocess
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"workbench"))
import pipeline as P
import assembly
import compile as compiler

def media(folder):
    for name,color in (("a.mp4","red"),("b.mp4","blue")):
        source=["-f","lavfi","-i","sine=frequency=330:duration=4"] if name=="b.mp4" else []
        subprocess.run(["ffmpeg","-loglevel","error","-y","-f","lavfi","-i",
                        f"color={color}:size=320x180:rate=30:duration=4",*source,
                        "-c:v","libx264",str(folder/name)],check=True)


class Delivery(unittest.TestCase):
    def test_two_sources(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(P,"PROJECTS",Path(tmp)),patch.object(compiler,"DRAFTS",tmp):
            pid=P.create("现场",aspect="16x9",mode="footage",video_type="vlog")
            media(P.pdir(pid)/"raw")
            def call(act,state=None,**kw):
                return assembly.handle(P,pid,{"act":act,"revision":(state or {}).get("revision"),**kw})
            state=call("scan",call("view"))
            self.assertFalse(state["issues"])
            a=state["files"]["a.mp4"]
            self.assertFalse(a["audio"])
            self.assertEqual(a["shots"][0]["tag"],"check")
            state=call("mark",state,name="a.mp4",shots=[{"start":0,"end":1.2,"label":"起步","tag":"keep"}])
            doc=call("local",state,target=0)["proposal"]
            self.assertEqual(len(doc["clips"]),2)
            a,b=doc["clips"]
            sound={"id":"rain","source":"b.mp4","in":.2,"out":2.2,"role":"ambient","volume":.8,
                   "anchor":b["id"],"offset":-.4}
            doc={**doc,"clips":[{**a,"caption":"出发"},{**b,"in":.5,"out":3.5,"speed":1.5,"volume":0}],"sounds":[sound]}
            state=call("save",state,plan=doc)
            result=call("preview",state)
            self.assertTrue(result["ready"])
            out=P.W(pid)/"footage"
            self.assertAlmostEqual(P.media_dur(out/"preview.mp4"),3.2,delta=.034)
            self.assertEqual(P.media_dims(out/"preview.mp4"),(640,360))
            for t,channel in [(.5,0),(1.8,2)]:
                pix=subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(out/"preview.mp4"),
                    "-an","-frames:v","1","-vf","scale=1:1","-f","rawvideo","-pix_fmt","rgb24","-"])
                self.assertGreater(pix[channel],200)
            tl=P.jload(out/"timeline.json")
            self.assertEqual(tl["location_audio"][0]["start"],.8)
            draft=compiler.compile_timeline(P.jload(out/"timeline.json"),name="check")
            content=P.jload(Path(tmp)/draft/"draft_content.json")
            self.assertAlmostEqual(content["duration"]/1e6,3.2,delta=.034)
            self.assertTrue(any(t["type"]=="text" for t in content["tracks"]))
            self.assertEqual(next(t for t in content["tracks"] if t["type"]=="audio")["segments"][0]["target_timerange"]["start"],800000)
            for key in ("sound:rain","video","original","cap"):
                result=call("switch",result,track=key,enabled=False)
            self.assertFalse(result["ready"])
            self.assertEqual(result["plan"],doc)
            with self.assertRaises(ValueError):
                call("push",result)
            result=call("preview",result)
            muted=P.jload(out/"timeline.json")
            self.assertFalse(muted["location_audio"])
            self.assertFalse(muted.get("captions"))
            self.assertTrue(all(c["hide_video"] and c["volume"]==0 for c in muted["aroll"]))
            pix=subprocess.check_output(["ffmpeg","-v","error","-ss","0.5",
                "-i",str(out/"preview.mp4"),"-frames:v","1","-vf","scale=1:1","-f","rawvideo","-pix_fmt","rgb24","-"])
            self.assertLess(max(pix),10)
            draft=compiler.compile_timeline(muted,name="muted")
            muted_draft=P.jload(Path(tmp)/draft/"draft_content.json")
            self.assertTrue(all(s["clip"]["alpha"]==0 for t in muted_draft["tracks"]
                                if t["type"]=="video" for s in t["segments"]))
            for key in ("sound:rain","video","original","cap"):
                result=call("switch",result,track=key,enabled=True)
            state=call("preview",result)
            self.assertEqual(P.jload(out/"timeline.json"),tl)
            state=call("undo",state)
            self.assertFalse(state["ready"])
            with self.assertRaises(ValueError):call("push",state)

if __name__=="__main__":
    unittest.main()
