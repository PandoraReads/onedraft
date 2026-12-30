"""An enabled full-screen end card can outlast narration without moving spoken words."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"workbench"))
import outro_timing as timing


class OutroTiming(unittest.TestCase):
    rows=[{"id":"L18","start":53.49,"end":57.21,"span_end":57.21},
          {"id":"L19","start":57.21,"end":57.71,"span_end":57.51,"guess":True}]
    shot={"id":"S_L19","layout":"brand-outro","from":"L19","to":"L19","mode":"full","layer":1}
    doc={"track_version":2,"lines":[{"id":"L18","text":"明天继续练。"},{"id":"L19","text":"—","role":"outro"}],
         "motion_shots":[shot]}

    def apply(self,doc=None,project=None,seconds=57.41,rows=None):
        return timing.schedule(rows or self.rows,project or {"mode":"tts"},doc or self.doc,seconds)

    def test_exact_project(self):
        result=self.apply()
        self.assertEqual(result[0],self.rows[0])
        self.assertEqual((result[-1]["start"],result[-1]["span_end"]),(57.21,60.21))
        self.assertEqual(result[-1]["end"],60.21)
        self.assertFalse(result[-1].get("guess"))
        self.assertEqual(self.apply(rows=result),result)
        self.assertEqual(self.rows[-1]["span_end"],57.51)

    def test_skips_disabled_and_other_shots(self):
        for change in ({"layout":"lesson-board"},{"to":"L18"},{"mode":"overlay"}):
            self.assertEqual(self.apply({**self.doc,"motion_shots":[{**self.shot,**change}]}),self.rows)
        self.assertEqual(self.apply(project={"mode":"tts","track_mutes":["motion:1"]}),self.rows)
        self.assertEqual(self.apply(seconds=0),self.rows)
        self.assertEqual(timing.schedule([],{},self.doc,5),[])

    def test_rejects_short_video_and_respects_silence(self):
        import preview_check
        card={"id":"S_L19","start":57.21}
        timeline={"outro":card,"overlays":[{"clip_id":"S_L19","start":57.21,"end":60.21,"src":"old.mp4"}]}
        timing.verify({},None)
        timing.verify(timeline,lambda src:3.0)
        with self.assertRaisesRegex(ValueError,"不足 3 秒"):
            timing.verify(timeline,lambda src:.5)
        silence="silence_end: 60.21 | silence_duration: 3.1"
        self.assertTrue(preview_check.findings(silence,60,60.21))
        self.assertFalse(preview_check.findings(silence,60,60.21,card))
        self.assertTrue(preview_check.findings(silence.replace("3.1","6.5"),60,60.21,card))
        self.assertEqual(self.apply(rows=self.apply(),project={"track_mutes":["motion:1"]}),self.rows)

    def test_existing_room_and_legacy(self):
        legacy={"lines":[self.doc["lines"][0],{**self.doc["lines"][1],
                "visual":{"type":"layout","layout":"brand-outro"}}]}
        self.assertEqual(self.apply(legacy,{"mode":"talking"},seconds=62)[-1]["span_end"],62)
        self.assertEqual(self.apply(legacy,{"mode":"talking"})[-1]["span_end"],60.21)
        self.assertEqual(self.apply(legacy,{"mode":"talking","track_mutes":["motion:1"]}),self.rows)

    def test_short_spoken_outro_and_no_double_extension(self):
        spoken={**self.doc,"lines":[self.doc["lines"][0],{"id":"L19","text":"我们明天见。"}]}
        row=self.apply(spoken)[-1]
        self.assertEqual(row["start"],57.21)
        self.assertEqual(row["span_end"],60.21)
        self.assertEqual(self.apply(spoken,seconds=62)[-1]["span_end"],62)
        self.assertLessEqual(self.apply(seconds=57.1)[-1]["start"],57.1)


if __name__=="__main__":
    unittest.main(argv=["test_outro_timing"])
