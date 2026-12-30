"""No network or model calls. Use simulated candidates and a temporary source pool."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"workbench"),str(ROOT/"engine"),str(ROOT/"motion/tools")]
import studio
import source_book as book
import pipeline as P
import track_plan as plan
import production
import flows


class TestProductionSafety(unittest.TestCase):
    def test_subscription_selected_for_one_job(self):
        import ai
        cfg={"tasks":{"voice":"paid","director":"local","asset_pick":"vision"},
             "providers":{"local":{"kind":"cli","name":"local"},"paid":{"kind":"api"},"vision":{"kind":"api"}}}
        body={"text":"做一个英语启蒙视频","text_cli":"local"}
        with patch.object(ai,"config",return_value=cfg):
            selected=studio.plan(body)
            self.assertEqual(selected["models"]["voice"]["id"],"local")
            self.assertEqual(selected["models"]["asset_pick"]["id"],"vision")
            self.assertEqual(cfg["tasks"]["voice"],"paid")
            with self.assertRaises(ValueError):studio.plan({**body,"text_cli":"paid"})
            token=studio.ACTIVE.set(selected)
            try:
                self.assertEqual(studio.for_task("voice"),"local")
                self.assertFalse(studio.for_task("asset_pick"))
            finally:
                studio.ACTIVE.reset(token)
            self.assertFalse(studio.for_task("voice"))

    def test_does_not_escalate(self):
        for policy in ("subscription","metered"):
            req={"text":"用免费素材做一个60秒英语启蒙视频","policy":policy}
            with patch.object(studio,"routes",return_value={}),patch.object(flows,"_kick") as start:
                draft=studio.plan(req)
                with self.assertRaises(ValueError):
                    studio.start({**req,"model_stamp":draft["model_stamp"],"confirmed":True})
                start.assert_not_called()
        ctx=studio.ACTIVE.set({"models":{"voice":{"id":"test","stamp":"earlier"}}})
        try:
            with self.assertRaises(ValueError):
                studio.gate("voice","test",{"kind":"cli","model":"changed"})
        finally:
            studio.ACTIVE.reset(ctx)

    def test_retry_and_interruption(self):
        with tempfile.TemporaryDirectory() as d,patch.object(flows,"FDIR",Path(d)),patch.object(flows,"FL",{}):
            job={"id":"studio-sample","pid":"","cid":"","status":"running","studio":{"policy":"local","mode":"footage"},
                 "steps":[{"key":"render","status":"done"},{"key":"check","status":"run"}]}
            flows._save(job)
            flows.load_all()
            f=flows.get(job["id"])
            self.assertEqual(f["status"],"interrupted")
            self.assertEqual(f["steps"][1]["status"],"todo")
            with self.assertRaises(ValueError):
                flows.skip(job["id"])
            f={**f,"status":"error","steps":[job["steps"][0],{"key":"check","status":"err"}]}
            production.prepare_retry(f)
            self.assertEqual(f["steps"][0]["status"],"todo")

    def test_license_and_missing_footage(self):
        pages={"query":{"pages":[{"title":"测试","extract":"公开资料","fullurl":"https://zh.wikipedia.org/"}]}}
        def item(i,license):
            return {"pageid":i,"title":"样本","imageinfo":[{"mime":"image/jpeg","url":"https://upload.wikimedia.org/test.jpg",
               "extmetadata":{"LicenseShortName":{"value":license}}}]}
        with patch.object(book,"public_json",side_effect=[pages,{"query":{"pages":[item(1,"CC0"),item(2,"unknown")]}}]):
            articles,photos=book.archive("样本")
            self.assertEqual(len(articles),1)
            self.assertEqual([c["id"] for c in photos],["commons_1"])
        with tempfile.TemporaryDirectory() as d,patch.object(P,"PROJECTS",Path(d)):
            pid=P.create("样本",mode="tts",video_type="portrait")
            doc={"track_version":2,"record_mode":"tts","lines":[{"id":"L1","text":"资料整理"}],
                 "materials":[{"id":"C1","from":"L1","to":"L1","type":"video","query":"commons_404"}]}
            f={"pid":pid,"warn":[],"studio":{"mode":"tts","kind":"portrait","policy":"subscription"}}
            result=book.bind(f,doc)
            plan.check_director(result,production.tracks.catalog(P))
            self.assertEqual(result["materials"],[])
            self.assertEqual(result["motion_shots"][0]["layout"],"lesson-board")
            self.assertTrue(any("待补" in w for w in f["warn"]))

    def test_replay_policy(self):
        with tempfile.TemporaryDirectory() as d,patch.object(P,"PROJECTS",Path(d)):
            pid=P.create("本地素材",mode="footage")
            p=studio.plan({"text":"只用本地素材剪成一个视频","pid":pid,"policy":"metered"})
            self.assertEqual(p["models"],{})
            self.assertNotIn("push",studio.steps(p))


if __name__=="__main__":
    unittest.main()
