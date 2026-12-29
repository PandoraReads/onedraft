"""Local-only tests for transitions between the library, editor and review."""
from pathlib import Path
from tempfile import TemporaryDirectory
import io
import sys
import unittest
from unittest.mock import patch

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"workbench"),str(ROOT/"engine")]
import pipeline as P
import project_agent as agent
import flows
import drafts
import review
import writer


class Edges(unittest.TestCase):
    def setUp(self):
        self.root=Path(self.enterContext(TemporaryDirectory())).resolve()
        scripts=self.root/"scripts"
        self.folder=scripts/"cid"
        self.folder.mkdir(parents=True)
        self.enterContext(patch.object(P,"PROJECTS",self.root/"projects"))
        self.enterContext(patch.multiple(drafts,SCRIPTS=scripts,PROJECTS=P.PROJECTS))
        self.enterContext(patch.multiple(writer,SCRIPTS=scripts,COVERS=self.root/"covers"))
        if hasattr(P,"OP"):
            self.enterContext(patch.multiple(P.OP,SCRIPTS=scripts,PROJECTS=P.PROJECTS,BREAKDOWN=self.root/"breakdown"))
        else:
            self.enterContext(patch.object(drafts,"ROOT",self.root))
            self.enterContext(patch.object(review,"ROOT",self.root))
        self.pid=P.create("练习")
        self.lines=[{"id":"L1","text":"看原句"},{"id":"L2","text":"再复述"}]

    def test_assistant(self):
        p=P.load(self.pid)
        P.save(self.pid,{**p,"script":"script.json"})
        P.jsave(P.pdir(self.pid)/"script.json",{"track_version":2,"lines":self.lines})
        (P.pdir(self.pid)/"raw"/"read.png").write_bytes(b"picture")
        agent._exec_single_op(self.pid,{"op":"broll_local","id":"L1","to":"L2","file":"read.png"})
        clip=P.TE.view(P,self.pid)["materials"][0]
        self.assertEqual((clip["from"],clip["to"],clip["source"]),("L1","L2","read.png"))
        with self.assertRaises(ValueError):
            agent._exec_single_op(self.pid,{"op":"broll_remove","id":"L2"})
        agent._exec_single_op(self.pid,{"op":"broll_remove","id":"L1","to":"L2"})
        self.assertFalse(P.TE.view(P,self.pid)["materials"])
        agent._exec_single_op(self.pid,{"op":"broll_add","id":"L1","query":"reading"})
        self.assertEqual(P.TE.view(P,self.pid)["materials"][0]["query"],"reading")
        agent._exec_single_op(self.pid,{"op":"set_layout","id":"L2","layout":"bo-checklist",
                                       "data":{"title":"核对","items":["检查"]}})
        self.assertEqual(P.TE.view(P,self.pid)["motion_shots"][0]["layout"],"bo-checklist")
        with self.assertRaises(ValueError):
            agent._exec_single_op(self.pid,{"op":"broll_ai_image","id":"L1"})
        with self.assertRaises(ValueError):
            agent._exec_single_op(self.pid,{"op":"broll_remove","id":"L1","clip_id":"missing"})
        self.assertTrue(list(P.pdir(self.pid).glob("script.tracks-*")))

    def test_cover_validation(self):
        from cover_batch import items, sizes, upload
        spec=sizes({"platform":["B站"]})
        rows=[{"size":size,"prompt":str(i),"id":"../bad","model":"other"} for size in spec for i in range(3)]
        self.assertEqual(len(items(rows,spec)),6)
        self.assertEqual(items(rows,spec)[0],{"size":"1024x1536","prompt":"0","id":"v1"})
        with self.assertRaises(ValueError):
            items(rows[:-1],spec)
        buf=io.BytesIO()
        Image.new("RGB",(8,8)).save(buf,format="PNG")
        upload(self.folder,buf.getvalue())
        with self.assertRaises(ValueError):
            upload(self.folder,b"invalid")
        self.assertEqual(len(list((self.folder/"cover").glob("*.png"))),1)
        with patch.object(writer.ai,"chat_json",side_effect=AssertionError("no submission")):
            with self.assertRaises(ValueError):
                writer.gen_cover({},"cid")

    def test_open_cover(self):
        import base64
        import covers
        import media
        from unittest.mock import MagicMock
        import jobs
        cfg = {"base_url":"https://example.invalid/v1","model":"demo","key":"dummy"}
        writer.wj(self.folder/"voice.json",{"lines":self.lines,"topic":"学习","aspect":"9x16"})
        rows = [{"prompt":f"题目{i}","size":"1024x1536","model":"other"} for i in range(3)]
        response = MagicMock()
        stream=io.BytesIO()
        Image.new("RGB",(1024,1536),"blue").save(stream,format="PNG")
        import json
        response.__enter__.return_value.read.return_value=json.dumps({"data":[{"b64_json":base64.b64encode(stream.getvalue()).decode()}]}).encode()
        with patch.object(media,"config",return_value={"ai_image":cfg}), patch.object(writer.ai,"chat_json",return_value={"items":rows}), \
                patch.object(jobs,"submit") as submitted,patch.object(covers,"build_opener") as opener:
            opener.return_value.open.return_value=response
            approved=writer.cover_info("cid")
            self.assertNotIn("key",approved)
            self.assertEqual(approved["count"],3)
            result=writer.gen_cover({},"cid",approved)
            self.assertEqual(submitted.call_args.args[0],"cover")
            writer.render_covers({},"cid",result["queued"],approved)
            self.assertEqual(opener.return_value.open.call_count,3)
            self.assertEqual(len(list((self.folder/"cover").glob("*.png"))),3)
            with self.assertRaises(ValueError):
                writer.gen_cover({},"cid",{**approved,"count":6})

    def test_review_project_update(self):
        import linked_edits
        pid=self.pid
        P.save(pid,{**P.load(pid),"script":"script.json","script_src":"scripts/cid/script.json"})
        source={"track_version":2,"lines":[{**line,"kw_fx":{"词":{"anim_in":"进入"}}} for line in self.lines]}
        old={"track_version":2,"lines":[self.lines[0],{**self.lines[1],"kw_fx":{"词":{"anim_out":"手动"}}}]}
        dst=P.pdir(pid)/"script.json"
        P.jsave(dst,old)
        P.jsave(self.folder/"script.json",source)
        pending=linked_edits.preview("cid")[0]
        self.assertEqual(pending["changes"],["L1"])
        self.assertEqual(pending["skipped"],["L2"])
        self.assertEqual(P.jload(dst),old)
        update=linked_edits.apply("cid",pending)
        current=P.jload(dst)
        self.assertEqual(current["lines"][1],old["lines"][1])
        self.assertEqual(current["lines"][0],source["lines"][0])
        with self.assertRaises(ValueError):
            linked_edits.apply("cid",pending)
        linked_edits.undo("cid",update)
        self.assertEqual(P.jload(dst),old)

    def test_home_and_creation(self):
        pid=P.create("素材工作流",mode="footage")
        P.save(self.pid,{**P.load(self.pid),"demo":True})
        with patch.object(drafts,"list_drafts",return_value={"cards":[]}):
            self.assertEqual(flows.board()["rows"][0]["pid"],pid)
        P.jsave(self.folder/"draft.json",{"topic":"阅读","links":{},"published_at":{"B站":"2026-11-01"}})
        totals=review.creation()["totals"]
        self.assertEqual(totals["project"]["all"],1)
        self.assertEqual(totals["publish"]["all"],0)


if __name__=="__main__":
    unittest.main()
