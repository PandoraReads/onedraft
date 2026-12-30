"""Exercise delivery failures using only temporary media and a synthetic draft."""
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"), str(ROOT/"engine")]
import pipeline as P
import cut_index
import delivery_guard as guard


class Delivery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        projects = patch.object(P,"PROJECTS",self.root)
        projects.start()
        self.addCleanup(projects.stop)
        self.pid = P.create("测试",mode="footage")
        self.src = P.pdir(self.pid)/"raw"/"clip.mp4"
        self.src.write_bytes(b"old")
        self.tl = {"duration":2,"overlays":[{"track":"素材","src":str(self.src),"start":0,"end":2}]}

    def test_independent_copy(self):
        state = {"plan":{"clips":[{"source":"clip.mp4"}]}}
        P.jsave(P.pdir(self.pid)/"assembly.json",state)
        folder = cut_index.cache(P,self.pid)
        sig = cut_index.signature(self.src)
        P.jsave(folder/(sig+".json"),{"stamp":sig,"name":self.src.name})
        (folder/(sig+"_1.jpg")).write_bytes(b"frame")
        (folder/"preview.mp4").write_bytes(b"old")
        child = P.derive(self.pid)
        self.assertFalse((P.pdir(child)/"raw"/self.src.name).samefile(self.src))
        self.assertEqual(P.jload(P.pdir(child)/"assembly.json"),state)
        self.assertIn(self.src.name,cut_index.view(P,child))
        self.assertTrue((cut_index.cache(P,child)/(sig+"_1.jpg")).exists())
        self.assertFalse((cut_index.cache(P,child)/"preview.mp4").exists())

    def test_safe_upload(self):
        child = self.root/"child.mp4"
        os.link(self.src, child)
        with self.assertRaises(ValueError):
            guard.receive(child,io.BytesIO(b"x"),10)
        self.assertEqual(child.read_bytes(),b"old")
        with self.assertRaises(FileExistsError):
            guard.receive(child,io.BytesIO(b"new"),3,exclusive=True)
        guard.receive(child,io.BytesIO(b"new"),3)
        self.assertEqual(child.read_bytes(),b"new")
        self.assertEqual(self.src.read_bytes(),b"old")

    def test_coverage(self):
        al = {"L2":{"start":1,"span_end":2}}
        guard.picture(self.tl,al)
        for extra in ({"end":1},{"blend":"alpha"},{"window":[1,2,3,4]},{"track":"装饰框"},{"src":""}):
            with self.assertRaisesRegex(ValueError,"L2"):
                guard.picture({**self.tl,"overlays":[{**self.tl["overlays"][0],**extra}]},al)
        doc = {"track_version":2,"record_mode":"tts","lines":[{"id":"L1","text":"测试"}],
               "aroll_shots":[{"id":"A1","from":"L1","to":"L1"}]}
        with self.assertRaisesRegex(ValueError,"画面"):
            P.TP.check_director(doc,P.TE.catalog(P))

    def test_preview_binds_inputs(self):
        p = P.load(self.pid)
        tl = {**self.tl,"input_revision":guard.revision(P,self.pid,p)}
        (P.W(self.pid)/"preview.mp4").write_bytes(b"preview")
        with self.assertRaisesRegex(ValueError,"预览"):
            guard.check_preview(P,self.pid,tl)
        guard.record_preview(P,self.pid,tl)
        guard.check_preview(P,self.pid,tl)
        for key in ("mode","camera_offset","voice_audio","bgm_volume","caption_variant","pkg_over"):
            self.assertNotEqual(tl["input_revision"],guard.revision(P,self.pid,{**p,key:"changed"}))
        with self.assertRaises(ValueError):
            guard.check_preview(P,self.pid,{**tl,"duration":3})
        self.src.write_bytes(b"replaced")
        with self.assertRaises(ValueError):
            guard.check_preview(P,self.pid,tl)

    def test_stale_state(self):
        pid = P.create("口播")
        P.jsave(P.W(pid)/"roughcut.json",{"cuts":[]})
        st = P.status(pid)
        P.jsave(P.pdir(pid)/"status.json",{**st,"stages":{"preview":{"state":"done"},"push":{"state":"done"}}})
        guard.update(P,pid,{"title":"改名"})
        self.assertEqual(P.status(pid)["stages"]["preview"]["state"],"done")
        guard.update(P,pid,{"caption_variant":"文字"})
        self.assertEqual(P.status(pid)["stages"]["preview"]["state"],"todo")
        self.assertFalse(P.status(pid)["source_dirty"])
        self.assertTrue(P.status(pid).get("tracks_dirty"))
        guard.update(P,pid,{"mode":"tts"})
        self.assertTrue(P.status(pid)["source_dirty"])
        with self.assertRaisesRegex(ValueError,"转写"):
            P.stage_timeline(pid,P.status(pid))
        with self.assertRaises(ValueError):
            guard.update(P,pid,[])

    def test_preview_geometry(self):
        from preview_window import geometry
        self.assertEqual(geometry({},(1920,1080),(1920,1080),3)[:3],(90,120,16))
        self.assertEqual(geometry({"shape":"circle"},(1080,1920),(1080,1920),3)[:3],(140,140,16))
        self.assertEqual(geometry({"size_px":300,"ratio":1,"margin_px":0},(1080,1920),(1080,1920),3)[:3],(100,100,0))

    def test_draft_receipt(self):
        data = {"duration":2000000,"tracks":[{"type":"video","name":"素材","segments":[{"material_id":"m"}]}],
                "materials":{"videos":[{"id":"m","path":str(self.src)}]}}
        root = self.root/"receipt"
        root.mkdir()
        for result in ("","草稿：","草稿：../receipt","草稿：receipt","草稿：receipt\n字幕跳过「句子」"):
            with self.assertRaises(ValueError):
                guard.receipt(result,self.tl,self.root)
        for extra in ({"tracks":[]},{"duration":5000000},{"materials":{}},
                      {"tracks":[{**data["tracks"][0],"name":"背景"}]}):
            P.jsave(root/"draft_content.json",{**data,**extra})
            with self.assertRaises(ValueError):
                guard.receipt("草稿：receipt",self.tl,self.root)
        P.jsave(root/"draft_content.json",data)
        self.assertEqual(guard.receipt("草稿： receipt",self.tl,self.root),"receipt")
        self.src.unlink()
        with self.assertRaises(ValueError):
            guard.receipt("草稿：receipt",self.tl,self.root)


if __name__ == "__main__":
    unittest.main()
