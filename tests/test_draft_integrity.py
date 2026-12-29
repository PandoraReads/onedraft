"""Offline regression checks for author intent and draft recovery."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"workbench"))
import ai
import drafts as D
import flows as F
import writer as W


class DraftTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        root = Path(tmp).resolve()
        self.folder = root/"scripts"/"demo"
        self.folder.mkdir(parents=True)
        for module, attrs in (
            (D, dict(SCRIPTS=self.folder.parent, PROJECTS=root/"projects", FEED=root/"feedback")),
            (W, dict(SCRIPTS=self.folder.parent, COVERS=root/"covers")),
            (F, dict(ROOT=root, FL={})),
        ):
            self.enterContext(patch.multiple(module, **attrs))
        if hasattr(F, "OP"):
            self.enterContext(patch.object(F.OP, "SCRIPTS", self.folder.parent))
        for fn in ("chat", "chat_json", "chat_json_msgs"):
            self.enterContext(patch.object(ai, fn, side_effect=AssertionError("offline")))
        self.voice = dict(lines=[dict(id="L1",text="要保留两个例子。" * 20),dict(id="L2",text="不要少。")],
                          topic="练习", confirmed_at="today", cover={"text":"新版"},title_options=["新标题"])
        W.wj(self.folder/"voice.json",self.voice)
        W.wj(self.folder/"draft.json",{"topic":"练习"})
        W.wj(self.folder/"script.json",{**self.voice,"id":"demo","cover":{"text":"旧版"},"title_options":["旧标题"]})

    def test_own(self):
        raw = "".join(x["text"] for x in self.voice["lines"])
        for text in (raw.replace("两个","三个",1), raw.replace("不要","要"), "完全不同"):
            W.wj(self.folder/"voice.json",{"lines":[dict(id="L1",text=text)]})
            with patch.object(W,"gen_voice",return_value={"lines":1}):
                result = F.s_own({"cid":"demo","input":{"rest":raw}}, {})
            self.assertFalse(W.get_voice("demo").get("confirmed_at"))
            self.assertTrue(result["pause"])
        W.wj(self.folder/"voice.json",dict(lines=self.voice["lines"]))
        with patch.object(W,"gen_voice",return_value={"lines":2}):
            F.s_own({"cid":"demo","input":{"rest":raw.replace("。","，")}}, {})
        self.assertTrue(W.get_voice("demo")["confirmed_at"])

    def test_change(self):
        for change in (dict(insert_after="L1",text="新的"),dict(delete=["L2"]),dict(changes=[{"id":"L2","after":"多一句"}])):
            W.wj(self.folder/"voice.json",self.voice)
            W.save_voice("demo",change)
            self.assertFalse(W.get_voice("demo")["confirmed_at"])
            self.assertTrue(D.list_drafts()["cards"][0]["director_stale"])
            with self.assertRaises(ai.AIError):
                W.gen_director({},"demo")

    def test_publish(self):
        f = self.folder/"发布文案.md"
        f.write_text("## B站\n### 标题\n历史版本")
        with patch.object(W,"common",return_value=""),patch.object(W,"recent_titles_text",return_value=""):
            for reply in ["无效", "## B站\n### 标题\n"]:
                with patch.object(ai,"chat",return_value=reply) as call,self.assertRaises(ai.AIError):
                    W.gen_publish({},"demo")
                self.assertIn("新版",str(call.call_args))
                self.assertTrue(f.read_text().endswith("历史版本"))
            with patch.object(ai,"chat",return_value="## B站\n### 标题\n更新成功"):
                W.gen_publish({},"demo")
            self.assertIn("更新成功",f.read_text())

    def test_request(self):
        with patch.object(F,"_kick"),patch.object(F,"_save"):
            data = {"action":"topic","text":"复习","aspect":"9x16"}
            first = F.start(data)
            self.assertEqual(first["id"],F.start(data)["id"])
            for name, value in {"aspect":"16x9","packaging_choice":"od-console","record_mode":"tts","duration":"60"}.items():
                self.assertNotEqual(first["id"],F.start({**data,name:value})["id"])

    def test_rounds(self):
        for idx in (1,2):
            name = f"demo_cover_r{idx}"
            path = W.COVERS/"out"/name/"1_v1.png"
            path.parent.mkdir(parents=True)
            path.write_bytes(bytes([idx]))
            W.collect_covers({},"demo",name,1)
        self.assertEqual({p.read_bytes() for p in (self.folder/"cover").iterdir()},{b"\1",b"\2"})


if __name__=="__main__":
    unittest.main()
