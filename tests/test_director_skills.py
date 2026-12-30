"""Offline workflow including personal isolation, skill versions and enabled status."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"workbench"))
import director as D
import skill_library as S
import writer


class Skills(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        p = patch.object(S,"STATE",self.folder/"store.json")
        p.start()
        self.addCleanup(p.stop)

    def post(self,action,slug="",**kwargs):
        return S.update(dict(action=action,id=slug,revision=S.library()["revision"],**kwargs))

    def test_builtin_contract(self):
        book = S.library()
        self.assertGreaterEqual(len(book["items"]),23)
        for row in book["items"]:
            self.assertTrue(row["enabled"])
            self.assertEqual(set(S.sections(row["body"])),set(S.HEADINGS))
        self.assertFalse(S.STATE.exists())
        for genre in D.PROFILES:
            b = D.brief({"video_type":genre},{"topic":"单词阅读","record_mode":"tts"},self.folder)
            self.assertIn("外语",b["skills"])
            self.assertNotIn("口播",b["skills"])
            self.assertEqual(set(D.PROFILES).intersection(x["id"] for x in b["selected"]),{genre})
            self.assertNotEqual(D.instructions(b,"plan"),D.instructions(b,"compose"))
            self.assertTrue(all(len(S.prompt(b["selected"],k))<=S.BUDGET for k in S.STAGES))
            self.assertTrue(D.finish({"lines":[]},b,{})["visual_direction"]["skill_versions"])
        self.assertIn("产品",D.brief({},{"topic":"软件教程"},self.folder)["skills"])

    def test_custom(self):
        b="---\nname: paper\ndescription: 教学\n---\n保留纸面固定参照物"
        x=self.post("import",body=b,title="白板",kind="tutorial",keywords="纸面")
        k=x["focus"]
        self.assertNotIn("白板",D.brief({},{"topic":"纸面教程"},self.folder)["skills"])
        with self.assertRaises(ValueError):
            self.post("toggle",k,enabled=True)
        self.post("toggle",k,enabled=True,approved=True)
        for title,expect in (("纸面教程",True),("纸面",False),("如何写字",False)):
            brief=D.brief({},{"topic":title},self.folder)
            self.assertEqual("保留纸面" in D.instructions(brief),expect)
        self.post("edit",k,body="题目先出现",title="白板",kind="all",keywords="")
        self.assertFalse(S.get(k)["enabled"])
        self.post("restore",k,version=1)
        self.assertIn("保留纸面",S.get(k)["body"])
        self.assertEqual(len(S.get(k)["history"]),3)
        self.post("remove",k)
        self.assertFalse(any(i["id"]==k for i in S.library()["items"]))

    def test_override(self):
        old=S.get("continuity")
        rev=S.library()["revision"]
        self.post("edit","continuity",body=old["body"].replace("对象","主体"))
        with self.assertRaises(ValueError):
            S.update(dict(action="toggle",id="continuity",revision=rev,enabled=True))
        self.post("restore","continuity",version=1)
        self.assertEqual(old["body"],S.get("continuity")["body"])
        self.post("toggle","continuity",enabled=False)
        self.assertNotIn("连续性",D.brief({}, {}, self.folder)["skills"])
        self.post("reset","continuity")
        self.assertTrue(S.get("continuity")["enabled"])
        self.assertIn("连续性",D.brief({}, {}, self.folder)["skills"])

    def test_validation(self):
        for payload in ({"body":""},{"body":"aa\x00"},{"body":"a"*50001},{"body":"text","kind":"other"},
                        {"body":"text","keywords":[]},{"body":"---\nbad"}):
            with self.assertRaises(ValueError):
                self.post("import",**payload)
        for action,key in (("remove","continuity"),("toggle","../catalog"),("unknown","vlog"),
                           ("edit","motion"),("restore","continuity")):
            with self.assertRaises(ValueError):
                self.post(action,key)
        with self.assertRaises(ValueError):
            S.update([])
        S.STATE.write_text("not valid")
        with self.assertRaises(ValueError):
            S.library()

    def test_director_pipeline(self):
        sample=json.loads(writer.sample_text())
        voice={**sample,"confirmed_at":"test","topic":"操作教程","opening":"开场","title_options":["读"],"chapters":["练习"],"aspect":"16x9"}
        key=self.post("import",body="# 测试\n按浅蓝色框定位操作区",title="示例")["focus"]
        self.post("toggle",key,enabled=True,approved=True)
        with patch.object(writer,"cdir",return_value=self.folder), patch.object(writer,"get_voice",return_value=voice), \
             patch.object(writer,"log"),patch.object(writer.D,"get_picks",return_value=[]), \
             patch.object(writer,"broll_rule",return_value=""),patch.object(writer.ai,"chat",side_effect=AssertionError), \
             patch.object(writer.ai,"chat_json",side_effect=[{"items":[]},sample]) as model:
            writer.gen_director({},"demo")
            self.assertEqual(model.call_count,2)
            for call in model.call_args_list:
                self.assertIn("浅蓝色框",call.args[2])
            out=writer.preview("demo")["direction"]
            self.assertIn("示例",out["skills"])
            self.assertNotIn("浅蓝色框",json.dumps(out,ensure_ascii=False))


    def test_review_and_repair(self):
        brief=D.brief({"video_type":"explainer"},{"topic":"数据增长 12%"},self.folder)
        self.assertIn("信息可视化",brief["skills"])
        self.assertIn("避免",S.prompt(brief["selected"],"compose"))
        doc=D.finish({"lines":[]},brief,{})
        self.assertIn("连续性",S.checklist(doc))
        old=S.get("continuity")["body"]
        self.post("edit","continuity",body=old+"\n新版专用验收")
        self.assertNotIn("新版专用验收",S.review_notes(doc))
        self.assertIn("连续性",S.review_notes(doc))
        self.post("toggle","continuity",enabled=False)
        self.assertNotIn("连续性",S.checklist(doc))
        self.assertEqual(S.checklist({}),{})

    def test_import_limit(self):
        for i in range(6):
            key=self.post("import",body=("详细步骤"*200),title="自建"+str(i))["focus"]
            self.post("toggle",key,enabled=True,approved=True)
        selection=S.select("tutorial","talking","软件录屏英语阅读照片数据")
        self.assertEqual(sum(r["custom"] for r in selection),5)
        for stage in S.STAGES:
            text=S.prompt(selection,stage)
            self.assertLessEqual(len(text),S.BUDGET)
            self.assertTrue(all(r["title"] in text for r in selection))
        self.assertEqual(S.prompt([],"plan"),"")

    def test_match_variants(self):
        for kind,mode,text,key in [("vlog","tts","出发","素材选取"),("explainer","screencast","入口","录屏合成"),
                                  ("explainer","talking","判断","口播")]:
            self.assertIn(key,[r["title"] for r in S.select(kind,mode,text)])
        self.assertFalse(S._matches({"rule":"unknown"},"tutorial","tts",""))
        self.assertTrue(S._matches({"rule":"data"},"vlog","tts","40%"))
        self.assertFalse(S._matches({"rule":"data"},"vlog","tts","散步"))
        with self.assertRaises(ValueError):
            self.post("import",body="原文",title="连续性")
        with self.assertRaises(ValueError):
            self.post("edit","continuity",body="缺少小节")
        with self.assertRaises(ValueError):
            S.get("missing")


    def test_preview(self):
        with patch.object(writer.ai,"chat",side_effect=AssertionError):
            result=S.preview({"text":"如何设置字幕","mode":"screencast","kind":"auto"})
        self.assertEqual(result["kind"],"tutorial")
        self.assertIn("录屏合成",[x["title"] for x in result["items"]])
        self.assertFalse(S.STATE.exists())
        for key in ("text","mode","kind"):
            with self.assertRaises(ValueError):
                S.preview({"text":"示范",key:["x"]})

if __name__=="__main__":
    unittest.main()
