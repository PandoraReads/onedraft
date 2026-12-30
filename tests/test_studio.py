import unittest
import sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"workbench"),str(ROOT/"engine")]
import director as D
import track_motion as TM
import track_plan as TP
import page_state as pages


class StudioTests(unittest.TestCase):
    def test_types(self):
        for text,key in [("介绍乔布斯，做一个电影感人物短片，有时间线和档案照片","portrait"),
                         ("用免费素材做一个 60 秒挖掘机英语启蒙视频","learning"),
                         ("把这个口播视频剪成小红书风格，强字幕、B-roll、卡点转场","social")]:
            self.assertEqual(D.choose({"topic":text},{}),key)
            self.assertEqual(D.choose({"topic":text,"video_type":"general"},{}),"general")

    def test_route(self):
        import studio
        x=studio.intent("用免费素材做一个 35 秒挖掘机英语启蒙视频。")
        self.assertEqual((x["mode"],x["duration"],x["free"],x["kind"]),("tts",35,True,"learning"))
        self.assertTrue(studio.intent("把这个口播视频剪成小红书风格，强字幕、B-roll、卡点转场。")["beats"])
        self.assertEqual(studio.intent("做一条1分20秒人物传记，横屏")["duration"],80)
        self.assertEqual(studio.intent("做一条1分20秒人物传记，横屏")["aspect"],"16x9")
        self.assertEqual(studio.intent("只用本地素材剪成视频")["policy"],"local")

    def test_preflight_and_identity(self):
        import studio,preview_check
        self.assertEqual(studio.intent("生成一个9:16 的60秒视频")["duration"],60)
        self.assertTrue(preview_check.caption_gaps([{"start":0,"end":.5,"text":"开头"}],
            [{"start":0,"end":1.6}]))
        self.assertFalse(preview_check.caption_gaps([{"start":0,"end":1.6,"text":"完整"}],
            [{"start":0,"end":1.6}]))
        token=studio.ACTIVE.set({"models":{},"policy":"local"})
        try:
            with self.assertRaises(ValueError):studio.gate("voice","x",{})
            import media
            with self.assertRaises(ValueError):media.search("local")
        finally:
            studio.ACTIVE.reset(token)

    def test_camera(self):
        import lens
        for bad in [{"motion":"arbitrary"},{"motion":"push_in","focus":[2,1]},{"motion":"pan_up","duration":float('nan')}]:
            with self.assertRaises(ValueError):lens.check(bad)
        self.assertIn("zoompan",lens.filter_for({"motion":"pan_right","focus":[.4,.5]},540,960,3))
        self.assertFalse(lens.filter_for({"motion":"hold"},540,960,3))

    def test_directed_events(self):
        data={"title":"跟读","items":[{"text":"dig"},{"text":"lift"}]}
        caps=TM.capabilities({"name":"lesson-board","vars":[]})
        actions=["reveal","reveal","compare","connect","hide","recall","replace","hold"]
        es=[{"action":k,"index":1 if i==0 else 2,"at":"L1",**({"label":"dump"} if k=="replace" else {})}
            for i,k in enumerate(actions)]
        cat={"styles":[],"layouts":[{"name":"lesson-board","vars":[{"id":"items"},{"id":"title"}],"capabilities":caps}]}
        shot={"id":"S1","from":"L1","to":"L1","layout":"lesson-board","data":data,"events":es}
        doc={"lines":[{"id":"L1","text":"试一试"}],"motion_shots":[shot]}
        TP.validate(doc,cat)
        val=pages.page_payloads(doc,{"L1":{"start":0,"span_end":3,"end":3}},[],(1080,1920))
        self.assertIn("dump",str(val["S1"]))
        with self.assertRaises(ValueError):pages.check_sequence([es[0],es[2]])

    def test_beats(self):
        import rhythm
        signal=[0.0]*2000
        pulses=[1.0 if i%50==10 else 0 for i in range(2000)]
        self.assertFalse(rhythm.grid(signal))
        self.assertGreaterEqual(len(rhythm.grid(pulses)),30)
        self.assertEqual(rhythm.snap(1.06,[1,2]),1)
        self.assertEqual(rhythm.snap(1.4,[1,2]),1.4)

    def test_qc(self):
        import preview_check
        self.assertIn("黑场",str(preview_check.findings("black_start:1 black_end:4 black_duration:3",20,20)))
        self.assertTrue(preview_check.findings("",20,35))
        self.assertFalse(preview_check.findings("",60,59))
if __name__=="__main__":
    unittest.main()
