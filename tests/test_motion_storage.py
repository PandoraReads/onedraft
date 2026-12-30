import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/s) for s in ("engine","workbench")]
import pipeline as P
import motion_versions as mv
import motion_storage as ms
import paths


class History(unittest.TestCase):
    def setUp(self):
        tmp=self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(P,"PROJECTS",Path(tmp)/"projects"))
        self.enterContext(patch.object(paths,"DRAFTS",str(Path(tmp)/"drafts")))
        self.root=P.pdir("demo")
        (self.root/"work").mkdir(parents=True)
        (self.root/"raw").mkdir()
        self.p={"title":"测试","aspect":"16x9","id":"demo"}
        P.save("demo",self.p)
        self.folder=mv._folder(P,"demo","S1",False)
        self.shot={"id":"S1","layout":"compare-card","from":"L1","to":"L2"}
        self.src=self.root/"raw"/"sample.mp4"
        for data in (b"first",b"second",b"last"):
            self.src.write_bytes(data)
            mv._record(P,self.folder,self.p,self.shot,self.src)
        self.rows=mv._read(P,self.folder)["items"]

    def do(self,act="scan",**kw):
        return ms.handle(P,"demo",{"act":act,**kw})

    def move(self,act,view,index=0):
        return self.do(act,revision=view["revision"],ids=[view["items"][index]["id"]])

    def test_protect_move_recover_and_delete(self):
        first=self.rows[0]["version"]
        P.save("demo",{**self.p,"motion_picks":{"S1":{"version":first}}})
        view=self.do()
        self.assertEqual(len(view["items"]),1)
        self.assertEqual(view["items"][0]["size"],6)
        moved=self.move("recycle",view)
        self.assertEqual([i["number"] for i in mv._group(P,"demo",self.p,self.shot,False)["items"]],[1,3])
        with self.assertRaises(ValueError): self.move("recycle",view)
        restored=self.move("restore",moved)
        self.assertTrue((self.folder/self.rows[1]["version"]).is_file())
        self.move("purge",self.move("recycle",restored))
        self.assertEqual(self.src.read_bytes(),b"last")
        self.assertTrue((self.folder/first).is_file())
        self.assertEqual([i["number"] for i in mv._group(P,"demo",self.p,self.shot,False)["items"]],[1,3])

    def test_reference_race_and_guard(self):
        view=self.do()
        with self.assertRaises(ValueError):self.move("purge",view)
        with self.assertRaises(ValueError):self.do("recycle",ids=["../raw/sample.mp4"],revision=view["revision"])
        P.jsave(self.root/"work/timeline.json",{"src":str(self.folder/self.rows[0]["version"])})
        with self.assertRaises(ValueError):self.move("recycle",view)
        draft=Path(paths.DRAFTS)/"copy"
        (draft/"Resources").mkdir(parents=True)
        P.jsave(draft/"Resources/onedraft-motion.json",[self.rows[1]["version"]])
        self.assertFalse(self.do()["items"])
        with patch.object(P,"status",return_value={"running":True}), self.assertRaises(ValueError):
            self.move("recycle",view)
        path=self.folder/self.rows[0]["version"]
        path.unlink()
        path.symlink_to(self.src)
        with self.assertRaises(ValueError): self.do()

    def test_returning_reference_prevents_purge_but_not_restore(self):
        moved=self.move("recycle",self.do())
        file=self.rows[0]["version"]
        draft=Path(paths.DRAFTS)/"legacy"
        draft.mkdir(parents=True)
        (draft/"draft_content.json").write_bytes(b"unreadable legacy copy")
        self.assertTrue(self.do()["unknown"])
        P.jsave(draft/"draft_content.json",{"src":file})
        active=self.do()
        self.assertTrue(active["items"][0]["locked"])
        with self.assertRaises(ValueError):
            self.move("purge",active)
        self.move("restore",active)
        self.assertTrue((self.folder/file).is_file())
        self.assertEqual(len(self.do()["items"]),1)
        self.assertEqual(ms.projects(P)[0]["id"],"demo")

    def test_cut_and_proxies(self):
        other=mv._folder(P,"demo","S1",True)
        for data in [b"old",b"current"]:
            self.src.write_bytes(data)
            mv._record(P,other,self.p,self.shot,self.src)
        self.assertEqual(len(self.do()["items"]),3)
        root=self.root/"work/motion_proxies"
        root.mkdir()
        (root/("a"*32+".jpg")).write_bytes(b"proxy")
        (root/"keep.mp4").write_bytes(b"original")
        self.assertEqual(self.do("cache",revision=self.do()["revision"])["cache"],0)
        self.assertTrue((root/"keep.mp4").exists())


if __name__=="__main__":
    unittest.main()
