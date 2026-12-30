import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"workbench"))
import director as D
import director_review as R
import writer
import pipeline as P


class Direction(unittest.TestCase):
    def test_choices(self):
        for s, k in [("我的旅行日记","vlog"),("如何导出视频","tutorial"),("为什么没用","explainer")]:
            self.assertEqual(D.choose({}, {"topic":s}), k)
            p = D.PROFILES[k]
            self.assertEqual(writer.packaging(p["pack"])["id"], p["pack"])
        self.assertEqual(D.choose({"video_type":"vlog"}, {"topic":"导出教程"}),"vlog")
        with self.assertRaises(ValueError):
            D.options({"video_type":"unknown"})
        with self.assertRaises(ValueError):
            D.options({"packaging_choice":"../x"})
        self.assertEqual(D.package({"packaging_choice":"none"}, {}, "tutorial"),"none")

    def test_alternate_packaging(self):
        import native_titles as titles
        import pyJianYingDraft as draft
        import pack_presets as presets
        catalog = writer.packagings()
        cases = [("explainer","od-sandbox","sandbox","蓝墨分区"),
                 ("tutorial","od-console","console-grid","青柠进度"),
                 ("explainer","od-verdict","evidence-sheet","青玉结论"),
                 ("tutorial","od-dispatch","dispatch","砖红批注"),
                 ("vlog","od-night","film-noir","夜幕白宋"),
                 ("tutorial","od-focus","keynote","蓝光选区"),
                 ("explainer","od-column","editorial-serif","墨绿金签"),
                 ("vlog","od-weekend","collage-zine","剪贴黄签"),
                 ("tutorial","od-practice","mint-workbook","薄荷题签"),
                 ("explainer","od-shapes","bauhaus","几何蓝标"),
                 ("vlog","od-story","warm-notebook","暖纸宋体"),
                 ("explainer","od-peach","peach-studio","杏桃圆体"),
                 ("explainer","od-watercolor","watercolor","水彩文楷"),
                 ("tutorial","od-swiss","swiss","瑞士红条"),
                 ("explainer","od-glass","glass-gradient","玻璃白卡"),
                 ("explainer","od-variety","neo-brutal-yellow","综艺描边"),
                 ("explainer","od-typewriter","line-art","黑金字幕")]
        styles = {x["name"] for x in json.loads((ROOT/"motion/catalog/layouts.json").read_text())["styles"]}
        for kind, pid, theme, title in cases:
            with self.subTest(pid=pid):
                self.assertIn(pid,D.PROFILES[kind]["alternatives"])
                self.assertIn(pid,catalog)
                self.assertIn(theme,styles)
                with tempfile.TemporaryDirectory() as folder:
                    brief=D.brief({"packaging_choice":pid,"video_type":kind},{},Path(folder))
                arc=D.PROFILES[kind]["alternatives"][pid]["arc"]
                for stage in ("plan","compose"):
                    self.assertIn(arc,D.instructions(brief,stage))
                self.assertEqual(D.finish({"lines":[]},brief,{})["visual_direction"]["arc"],arc)
                other="tutorial" if kind=="vlog" else "vlog"
                self.assertEqual(D.profile_for(other,pid)["arc"],D.PROFILES[other]["arc"])
                self.assertEqual(D.package({}, {}, kind),D.PROFILES[kind]["pack"])
                self.assertEqual(D.package({"packaging_choice":pid},{},kind), pid)
                cfg = {"packaging":pid}
                pk = writer.packaging(pid)
                self.assertEqual(P.packaging_of(cfg),pk)
                self.assertEqual(P.style_name(cfg),theme)
                self.assertEqual(P.style_name({**cfg,"style_custom":True,"style":"swiss"}),"swiss")
                self.assertIn("「"+title+"」",writer.title_presets_text(pk))
                tl = {"captions":{},"titles":[{"text":"标题"}],"overlays":[{"track":"章节条"}],
                      "aroll":{},"sfx_auto":{},"bgm":{"volume":.22}}
                P.apply_packaging(tl,cfg,{"lines":[{"keywords":["阅读"]}]},[],False)
                self.assertEqual(tl["packaging"],pid)
                self.assertEqual(tl["titles"][0]["preset"],title)
                self.assertEqual(bool(tl["overlays"]),pk["chapter"]["style"] != "none")
                self.assertEqual(tl["bgm"]["volume"],pk["bgm"]["volume"])
                cap=tl["captions"]
                self.assertIn(cap["font"],draft.FontType.__members__)
                self.assertEqual(cap["keywords"],presets.captions_of(pk)["keywords"])
                for canvas in [(1080,1920),(1920,1080)]:
                    span=draft.Timerange(0,2_000_000)
                    self.assertTrue(titles.title_segment("阅读",span,title,240,canvas).export_material())
                    self.assertTrue(presets.caption_segment("阅读原文",span,cap,canvas,["阅读"]).export_material())

    def test_package_catalog(self):
        import server
        featured = {pid for profile in D.PROFILES.values() for pid in (profile["pack"], *profile["alternatives"])}
        self.assertEqual(len(featured), 20)
        rows = [p for p in server._pk_list() if not p.get("custom")]
        self.assertEqual({p["id"] for p in rows}, featured | {"none"})
        self.assertEqual([p["order"] for p in rows if p["id"] != "none"], list(range(1,21)))
        self.assertEqual([r["name"] for r in rows[-7:]], [
            "暖纸故事","杏桃种草","水彩读书","瑞士干货","雾光发布","反转综艺","黑金打字"])
        self.assertTrue(all(len(r["caption_variants"]) == 2 for r in rows[-7:]))
        self.assertEqual(P.packaging_of({})["id"], "od-explain")
        self.assertEqual(P.packaging_of({"packaging":"none"})["id"], "none")
        self.assertEqual(P.packaging_of({"packaging":"missing-pack"})["id"], "od-explain")
        self.assertEqual(D.package({"packaging_choice":"custom-foo"}, {}, "tutorial"), "custom-foo")
        sample = json.loads(server.build_packaging_sample_json())
        self.assertEqual(sample["caption_variants"], writer.packaging("od-explain")["caption_variants"])
        self.assertIsInstance(sample["aroll_fx"], dict)
        for old, target in D.PACK_REDIRECTS.items():
            with self.subTest(old=old):
                self.assertIn(target, featured)
                self.assertFalse((ROOT/"engine/presets/packaging"/(old+".json")).exists())
                self.assertEqual(D.package({"packaging_choice":old}, {}, "tutorial"), target)
                self.assertEqual(writer.packaging(old)["id"],target)
                self.assertEqual(P.packaging_of({"packaging":old})["id"],target)
                self.assertEqual(P.packaging_of({},{"packaging_preset":old})["id"],target)
                self.assertNotIn(old+"（",writer.packagings())
        with tempfile.TemporaryDirectory() as folder, patch.object(server.OP, "CONF_DIR", Path(folder)):
            with self.assertRaisesRegex(ValueError,"保留|内置"):
                server.upload_packaging_preset({"id":"warm-story","raw_json":json.dumps(sample)})

    def test_launch_packaging(self):
        import pyJianYingDraft as draft
        motion = P._motion_decision_lib()["by_layout"]
        catalog = json.loads((ROOT / "motion/catalog/layouts.json").read_text())
        for old, pid, layout, transition, variant in [
            ("glass-launch", "od-glass", "glass-hero", "模糊", "white"),
            ("p06-punch-zoom", "od-glass", "glass-hero", "模糊", "card"),
            ("variety-fun", "od-variety", "variety-pop", "弹跳", "yellow"),
            ("p14-silent-sfx-text", "od-typewriter", "multi-cursor", "叠化", "gold")]:
            with self.subTest(pid=pid, old=old):
                self.assertEqual(D.pack_id(old),pid)
                pack = writer.packaging(pid)
                profile = D.profile_for("explainer", pid)
                self.assertIn(layout, profile["example"])
                self.assertIn(motion[layout]["tone"], pack["layout_tones"])
                pool = [{"name":"compare-card"}, {"name":layout}]
                self.assertEqual(D.rank(pool,"explainer",False,pid)[0]["name"],layout)
                self.assertEqual(D.rank(pool,"explainer",False)[0]["name"],"compare-card")
                settings = {"packaging":old, "caption_variant":variant, "pkg_over":{"bgm":{"volume":.13}}}
                tl = {"captions":{}, "titles":[{"text":"发布"}], "aroll":{}, "sfx_auto":{}, "sfx":[],
                      "overlays":[{"track":track,"start":0,"end":3} for track in ("版式","录屏")],
                      "bgm":{"volume":.22}}
                P.apply_packaging(tl,settings,{"lines":[]},[(1,0),(2,8)],False)
                self.assertEqual(tl["packaging"],pid)
                self.assertEqual(tl["bgm"]["volume"],.13)
                self.assertEqual(tl["transitions"][0]["name"],transition)
                self.assertIn(transition,draft.TransitionType.__members__)
                self.assertIn(tl["sfx_auto"]["events"]["title"], catalog["sfx"])
                self.assertEqual("sticker_auto" in tl, pid == "od-variety")
                self.assertEqual(tl["captions"]["keywords"],next(
                    v["captions"]["keywords"] for v in pack["caption_variants"] if v["id"] == variant))
                for ov in tl["overlays"]:
                    self.assertIn(ov["anim_in"],draft.IntroType.__members__)
                for v in pack["caption_variants"]:
                    cap = v["captions"]
                    self.assertIn(cap["font"],draft.FontType.__members__)
                    if cap.get("anim_in"):
                        self.assertIn(cap["anim_in"],draft.TextIntro.__members__)
                self.assertEqual(settings["packaging"], old)

    def test_package_fit(self):
        for pid, intent, layout in (("od-glass","concept","glass-hero"),
                                    ("od-variety","fun","variety-pop"),
                                    ("od-typewriter","process","multi-cursor")):
            with self.subTest(pid=pid), tempfile.TemporaryDirectory() as folder:
                brief = D.brief({"packaging_choice":pid,"video_type":"explainer"},{},Path(folder))
                response = {"items":[{"id":"L1","shot":"L1","intent":intent,"suit":"layout"}]}
                lines = [{"id":"L1","text":"我们先把今天拍下来的几段画面放在一起，再看看哪一段最适合放在开头。"}]
                with patch.object(writer.ai,"chat_json",return_value=response):
                    plan = writer.plan_layouts_for_director(lines,writer.packaging(pid),context=brief)
                    self.assertIn("→ "+layout+"(",plan)
                    with patch.object(writer,"_layout_dur_map",return_value={layout:120}):
                        short = writer.plan_layouts_for_director(lines,writer.packaging(pid),context=brief)
                        self.assertNotIn(layout+"(",short)
                with (patch.object(P,"load",return_value={"packaging":pid,"video_type":"explainer"}),
                      patch.object(P,"_script",return_value={"lines":lines}),
                      patch.object(writer.ai,"chat_json",return_value={"intent":intent})):
                    result = P.motion_analyze("demo", {"id":"L1"})
                    self.assertEqual(result["recommendations"][0]["name"],layout)
                    self.assertLessEqual(len(result["recommendations"]),5)
                response_screen = {"items":[{**response["items"][0],"suit":"screen"}]}
                with patch.object(writer.ai,"chat_json",return_value=response_screen):
                    screen = writer.plan_layouts_for_director(lines,writer.packaging(pid),context=brief)
                    self.assertNotIn(layout+"(",screen)

    def test_transferred_packaging(self):
        for old, new, variant in [("peach-soft","od-peach","dark"), ("warm-story","od-story","white"),
                                  ("swiss-dry","od-swiss","plain"), ("watercolor-read","od-watercolor","white")]:
            p = {"packaging":old,"caption_variant":variant,"pkg_over":{"bgm":{"volume":.17}}}
            tl = {"captions":{},"titles":[],"overlays":[],"aroll":{},"sfx_auto":{},"bgm":{"volume":.22}}
            P.apply_packaging(tl,p,{"lines":[]},[(1,0),(2,8)],False)
            self.assertEqual(tl["packaging"],new)
            self.assertEqual(tl["captions"]["color"],writer.packaging(new)["caption_variants"][1]["captions"]["color"])
            self.assertEqual(tl["bgm"]["volume"],.17)
            self.assertEqual(tl["transitions"][0]["at"],8)
            self.assertEqual(p["packaging"],old)

    def test_planning(self):
        voice = json.loads(writer.sample_text())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"a").mkdir()
            (root/"a/breakdown.json").write_text(json.dumps({"source":{"title":"导出教程"},"structure":["操作","核对"]}))
            brief = D.brief({"video_type":"tutorial"},{**voice,"topic":"导出教程"},root)
            self.assertEqual(len(brief["cases"]),1)
            self.assertIn("操作",D.instructions(brief))
            doc = D.finish(voice,brief,{"analysis":{"question":"怎么做"},"items":[{"id":"L1","shot":"L1","subject":"操作"}]})
            self.assertEqual(doc["visual_direction"]["question"],"怎么做")
            self.assertEqual(doc["video_type"],"tutorial")
            self.assertTrue(doc["visual_direction"]["shots"])
            self.assertEqual(D.rank([{"name":"receipt"},{"name":"workflow-flow"}],"tutorial",True)[0]["name"],"workflow-flow")

    def test_audit(self):
        lines = [{"id":f"L{i}","text":"字"} for i in range(4)]
        shots = [{"id":str(i),"from":l["id"],"to":l["id"],"layout":"recap","data":{"title":"标题"*12}} for i,l in enumerate(lines)]
        doc = {"lines":lines,"motion_shots":shots}
        warnings = "".join(R.audit(doc))
        self.assertIn("切换",warnings)
        self.assertIn("阅读",warnings)
        self.assertFalse(R.audit({"lines":lines}))
        self.assertTrue(R.samples({"overlays":[{"start":1,"end":3,"events":[{"time":2}]}]},5))

    def test_project(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(P,"PROJECTS",Path(folder)):
            pid=P.create("操作教程",video_type="tutorial")
            self.assertEqual(P.load(pid)["packaging"],"od-tutorial")
            R.handle(P,pid,{"action":"type","video_type":"vlog"})
            self.assertEqual(P.load(pid)["video_type"],"vlog")
            with self.assertRaises(ValueError):
                R.handle(P,pid,{"action":"frames"})
            with self.assertRaises(ValueError):
                R.handle(P,pid,{"action":"vision"})

    def test_legacy_review_uses_displayed_tracks_without_migrating(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(P,"PROJECTS",Path(folder)):
            pid=P.create("review")
            P.save(pid,{**P.load(pid),"script":"script.json"})
            path=P.pdir(pid)/"script.json"
            P.jsave(path,{"lines":[{"id":"L1","text":"演示","visual":{"type":"screen","need":"操作"}}]})
            original=path.read_bytes()
            result=R.handle(P,pid,{"action":"audit"})
            self.assertFalse(result["frames_ready"])
            self.assertEqual(result["board"][0]["id"],"R_L1")
            with patch.object(R,"review",return_value={}) as review:
                R.handle(P,pid,{"action":"review","confirmed":True})
                self.assertEqual(review.call_args.args[0]["screen_shots"][0]["id"],"R_L1")
            self.assertEqual(path.read_bytes(),original)

    def test_checks_and_review(self):
        import ai
        import subprocess
        with tempfile.TemporaryDirectory() as folder, patch.object(P,"PROJECTS",Path(folder)):
            pid=P.create("vlog")
            p=P.load(pid)
            lines = [{"id":"L1","text":"字"}]
            doc={"lines":lines,"motion_shots":[{"id":"m","from":"L1","to":"L1","mode":"inset","corner":"br",
                 "events":[{"at":"L1","time":.4},{"at":"L1","time":.5}]}],
                 "aroll_shots":[{"id":"p","from":"L1","to":"L1","mode":"pip","corner":"br"}]}
            P.save(pid,{**p,"script":"script.json"})
            P.jsave(P.pdir(pid)/"script.json",doc)
            report="".join(R.handle(P,pid,{"action":"audit"})["issues"])
            self.assertIn("同角",report)
            self.assertIn("强调过密",report)
            self.assertIn("过短",report)
            P.jsave(P.W(pid)/"timeline.json",{"duration":2,"track_revision":R.TE._revision(doc,{},p)})
            subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i","color=s=320x180:d=2",
                "-c:v","libx264",str(P.W(pid)/"preview.mp4")],check=True)
            with self.assertRaises(ValueError):
                R.frames(P,pid,p,-1)
            with self.assertRaises(ValueError):
                R.frames(P,pid,p,42)
            self.assertTrue(R.handle(P,pid,{"action":"audit"})["frames_ready"])
            for status in ({"running":True},{"tracks_dirty":True}):
                with patch.object(P,"status",return_value=status):
                    self.assertFalse(R.handle(P,pid,{"action":"audit"})["frames_ready"])
                    with self.assertRaises(ValueError):
                        R.handle(P,pid,{"action":"frames"})
            frames=R.handle(P,pid,{"action":"frames"})
            self.assertTrue(frames["frames"][0]["image"].startswith("data:image/jpeg"))
            with patch.object(ai,"chat_json_msgs",return_value={"issues":["测试"]}) as model:
                with patch.object(ai,"config",return_value={"tasks":{}}):
                    with self.assertRaises(ValueError):
                        R.handle(P,pid,{"action":"review","confirmed":True})
                    model.assert_not_called()
                with patch.object(ai,"config",return_value={"tasks":{"director_review":"test","director_vision":"test"}}):
                    for task in ("review","vision"):
                        self.assertEqual(R.handle(P,pid,{"action":task,"confirmed":True})["issues"],["测试"])
                        self.assertEqual(model.call_args.kwargs["max_rounds"],1)
                    self.assertEqual(model.call_args.args[1][0]["content"][2]["type"],"image_url")

    def test_workflow(self):
        import drafts
        with tempfile.TemporaryDirectory() as folder, patch.object(drafts,"SCRIPTS",Path(folder)):
            cid=drafts.new_topic({"topic":"复盘","video_type":"tutorial"})["id"]
            drafts.save_meta(cid,{"video_type":"vlog","packaging_choice":"none"})
            m=json.loads((Path(folder)/cid/"draft.json").read_text())
            self.assertEqual(D.package(m,{},D.choose(m,{})),"none")
            self.assertEqual(m["video_type"],"vlog")
            self.assertEqual(D.package({},{"packaging_preset":"warm-story"},"vlog"),"od-story")
            b=D.brief(m,{"topic":"英语阅读"},Path(folder))
            self.assertIn("外语",b["skills"])
            items=[{"id":"L1","shot":"L1"},{"id":"L2","shot":"L1"}]
            doc=D.finish({"lines":items},b,{"items":items})
            self.assertEqual(doc["visual_direction"]["shots"][0]["to"],"L2")


    def test_script_to_project(self):
        sample=json.loads(writer.sample_text())
        items=[{"id":l["id"],"subject":"阅读","shot":"L2" if l["id"]=="L3" else l["id"],
                "suit":"layout" if l["id"] in ("L2","L3") else "aroll","why":"保留原句","beat":"逐步出现"}
               for l in sample["lines"]]
        voice={**sample,"confirmed_at":"test","topic":"阅读","opening":"开场","title_options":["读"],"chapters":["练习"],
               "aspect":"16x9","video_type":"explainer","packaging_preset":"od-explain"}
        with tempfile.TemporaryDirectory() as folder, patch.object(P,"PROJECTS",Path(folder)/"projects"), \
             patch.object(writer,"cdir",return_value=Path(folder)),patch.object(writer,"get_voice",return_value=voice), \
             patch.object(writer.D,"get_picks",return_value=[]),patch.object(writer,"broll_rule",return_value=""), \
             patch.object(writer,"log"),patch.object(writer.ai,"config",return_value={"tasks":{"director_plan":"test"}}), \
             patch.object(writer.ai,"chat",side_effect=AssertionError), \
             patch.object(writer.ai,"chat_json",side_effect=[{"analysis":{"arc":"结果 → 演示"},"items":items},sample]) as model:
            writer.wj(Path(folder)/"draft.json",{"video_type":"tutorial","packaging_choice":"od-vlog"})
            writer.gen_director({},"test")
            self.assertEqual([c.args[0] for c in model.call_args_list],["director_plan","director"])
            self.assertIn("保留原句",model.call_args.args[2])
            view=writer.preview("test")
            self.assertEqual(view["video_type"],"tutorial")
            self.assertEqual(view["packaging"],"od-vlog")
            self.assertEqual(view["direction"]["shots"][1]["to"],"L3")
            self.assertEqual(len(view["direction"]["shots"][1]["beats"]),2)
            self.assertEqual(view["style"],"warm-notebook")
            motion = next(c for c in view["board"] if c["lane"]=="动效")
            self.assertEqual([motion["from"],motion["to"]],["L2","L3"])
            self.assertIn("L3",motion["beats"][-1])
            pid=P.create("test",script_src=Path(folder)/"script.json")
            self.assertEqual(P.load(pid)["packaging"],"od-vlog")
            self.assertEqual(P.load(pid)["video_type"],"tutorial")


if __name__ == "__main__":
    unittest.main()
