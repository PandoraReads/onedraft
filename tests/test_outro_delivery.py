"""Exercise a real edit through preview and an isolated, readable Jianying draft."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_cut_delivery import P, compiler


class OutroDelivery(unittest.TestCase):
    def test_spoken_base_is_not_stretched(self):
        with tempfile.TemporaryDirectory(prefix="OneDraft test's ") as tmp,patch.object(P,"PROJECTS",Path(tmp).resolve()/"projects"),patch.object(compiler,"DRAFTS",tmp):
            self.enterContext(patch.object(P.OP,"DATA_ROOT",Path(tmp).resolve()))
            pid=P.create("片尾测试",mode="talking",aspect="16x9")
            project=P.pdir(pid)
            work=P.W(pid)
            P.sh(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=480x270:rate=30",
                  "-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","2.2",
                  "-c:v","libx264","-c:a","aac",str(project/"raw"/"test.mp4")])
            P.save(pid,{**P.load(pid),"script":"script.json","aroll":"test.mp4","bgm":"","look":"","packaging":"none"})
            doc={"lines":[{"id":"L1","text":"你好","visual":{"type":"aroll"}},
                          {"id":"L2","text":"—","role":"outro","visual":{"type":"aroll"}}],
                 "track_version":2,"materials":[],"aroll_shots":[],"screen_shots":[],
                 "motion_shots":[{"id":"S2","layout":"brand-outro","from":"L2","to":"L2","mode":"full",
                                  "data":{"brand":"OneDraft","tag":"测试","slogan":"下次见"}}]}
            P.jsave(project/"script.json",doc)
            P.jsave(work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":2.2}]})
            P.jsave(work/"captions.json",{"captions":[{"text":"你好","start":0,"end":2.0}]})
            P.jsave(work/"transcript_cut.json",{"segments":[{"start":0,"end":2.0,"text":"你好",
                    "tokens":[{"t":"你","start":0},{"t":"好","start":1.65}]}]})
            cuts=(work/"roughcut.json").read_bytes()
            st=P.status(pid)
            for stage in (P.stage_align,P.stage_layouts,P.stage_broll,P.stage_timeline,P.stage_preview):
                stage(pid,st)
            self.assertFalse(st.get("preview_warning"), st.get("preview_warning"))
            tl=P.jload(work/"timeline.json")
            self.assertEqual((work/"roughcut.json").read_bytes(),cuts)
            outro=next(o for o in tl["overlays"] if o.get("clip_id")=="S2")
            self.assertEqual(outro["src"],f"projects/{pid}/work/tracks/motion-S2.mp4")
            self.assertEqual(tl["duration"],5)
            self.assertEqual(tl["outro"]["start"],2)
            self.assertFalse(tl["aroll"].get("pip_spans"))
            self.assertAlmostEqual(P.media_dur(work/"preview.mp4"),5,delta=.06)
            name=compiler.compile_timeline(tl,name="test-end-card")
            draft=P.jload(Path(tmp)/name/"draft_content.json")
            ranges={t.get("name"):t["segments"][-1]["target_timerange"] for t in draft["tracks"] if t["segments"]}
            self.assertEqual(ranges["动效 1"],{"start":2000000,"duration":3000000})
            self.assertEqual(ranges["口播"]["duration"],2200000)
            self.assertEqual(draft["duration"],5000000)


if __name__=="__main__":
    unittest.main(argv=["test_outro_delivery"])
