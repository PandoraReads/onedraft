"""Offline checks of the project Agent, native title edits and chapter timing."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"),str(ROOT/"engine"),str(ROOT/"motion/tools")]
import pipeline as P
import project_agent as agent


class Editor(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(P,"PROJECTS",Path(tmp.name)))
        self.pid="editor"
        self.root=P.pdir(self.pid)
        self.work=self.root/"work"
        self.work.mkdir(parents=True)
        (self.root/"raw").mkdir()
        self.p={"id":self.pid,"title":"测试项目","mode":"talking","aspect":"16x9","aroll":"talk.mp4",
                "video_type":"tutorial","packaging":"od-tutorial","script":"script.json"}
        P.save(self.pid,self.p)
        lines=[{"id":f"L{i+1}","text":"讲解","visual":{"type":"aroll"}} for i in range(3)]
        self.doc={"lines":[{**lines[0],"visual":{"type":"aroll","title":{"text":"标题"}}},
                           {**lines[1],"chapter":2},lines[2]],"chapters":["准备","讲解"],"track_version":2,
                  "motion_shots":[{"id":"S1","layout":"numbered-list","from":"L1","to":"L3","mode":"overlay",
                     "target":"aroll","data":{"title":"测试","items":[{"text":"要点"}]},
                     "events":[{"action":"reveal","at":"L1","index":1}]}]}
        P.jsave(self.root/"script.json",self.doc)
        P.jsave(self.work/"captions.json",{"captions":[{"text":"字幕","start":0,"end":1}]})
        P.jsave(self.work/"align.json",[{"id":l["id"],"start":i*60+.5,"end":i*60+59,"span_end":(i+1)*60}
                                      for i,l in enumerate(lines)])
        P.jsave(self.work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":181}]})

    def test_agent_proposal_and_undo(self):
        ops=[{"op":"update_project","caption_style":{"size":12,"anim_in":"弹入"},
              "pkg_over":{"pip":{"anim_in":"slide","border_px":3,"shadow_opacity":40},
                          "titles":{"size":21,"anim_in":"none"},"sfx":{"density":"low"},"stickers":{"density":"mid"}}},
             {"op":"set_layout","clip_id":"S1","mode":"inset","corner":"tl","target":"aroll"},
             {"op":"set_presenter","id":"L1","to":"L3","mode":"pip","corner":"bl"}]
        # A separate window cannot be the background of its own overlay.
        ops[1]={**ops[1],"mode":"full","target":""}
        msg="字幕改成12号，小窗滑入，动效改成全屏，人物放在左下"
        with patch.object(agent.ai,"chat_json_msgs",return_value={"reply":"拟修改","ops":ops}) as mock:
            result=agent.chat_scoped("project",self.pid,{"message":msg})
        messages=mock.call_args.args[1]
        self.assertIn("set_presenter",messages[0]["content"])
        self.assertIn("od-tutorial",messages[-1]["content"])
        self.assertIn("S1",messages[-1]["content"])
        self.assertEqual(P.load(self.pid),self.p)
        target={"msg_id":result["agent_msg"]["id"]}
        agent.apply_ops_scoped("project",self.pid,target)
        p=P.load(self.pid)
        self.assertEqual(p["caption_style"]["size"],12)
        self.assertEqual(p["pkg_over"]["pip"]["anim_in"],"slide")
        doc=P._script(self.pid,p)
        self.assertEqual(doc["aroll_shots"][0]["corner"],"bl")
        motion=doc["motion_shots"][0]
        self.assertEqual(motion["mode"],"full")
        self.assertFalse(motion.get("target"))
        self.assertEqual(motion["events"],self.doc["motion_shots"][0]["events"])
        agent.undo_scoped("project",self.pid,target)
        self.assertEqual(P.load(self.pid),self.p)
        self.assertEqual(P._script(self.pid,self.p),self.doc)

    def test_agent_boundaries(self):
        for item in ({"caption_style":{"size":800}},{"pkg_over":{"titles":{"size":-1}}},
                     {"pkg_over":{"pip":{"anim_in":"bad"}}},{"packaging":"bad-id"},
                     {"pkg_over":{"chapter":{"style":"x"}}},{"random":"bad"}):
            with self.assertRaises(ValueError):
                agent._exec_single_op(self.pid,{"op":"update_project",**item})
        self.assertEqual(P.load(self.pid),self.p)
        agent._exec_single_op(self.pid,{"op":"set_layout","clip_id":"S1","mode":"inset","corner":"tr"})
        self.assertEqual(P._script(self.pid,self.p)["motion_shots"][0]["mode"],"inset")
        agent._exec_single_op(self.pid,{"op":"set_layout","clip_id":"S1","act":"remove"})
        self.assertFalse(P._script(self.pid,self.p).get("motion_shots"))
        agent._exec_single_op(self.pid,{"op":"text_fx","track":"cap","index":0,"scope":"one","value":{"anim_in":"弹入"}})
        self.assertTrue(P.load(self.pid)["caption_style"]["clip_fx"])

    def test_local_batch_and_caption(self):
        a={"op":"update_project","pkg_over":{"pip":{"anim_in":"drop"}}}
        with self.assertRaises(ValueError):
            agent.apply_ops(self.pid,{"ops":[a,{"op":"set_layout","clip_id":"S1","mode":"invalid"}]})
        self.assertEqual(P.load(self.pid),self.p)
        change={"op":"set_caption","index":0,"text":"新的字幕"}
        result=agent.apply_ops(self.pid,{"ops":[change]})
        self.assertEqual(P.jload(self.work/"captions.json")["captions"][0],{"text":"新的字幕","start":0,"end":1})
        self.assertEqual(P._script(self.pid,self.p),self.doc)
        agent.undo(self.pid,{"undo_id":result["undo_id"]})
        self.assertEqual(P.jload(self.work/"captions.json")["captions"][0]["text"],"字幕")

    def test_proposal_becomes_stale(self):
        change={"op":"update_project","pkg_over":{"titles":{"size":18}}}
        with patch.object(agent.ai,"chat_json_msgs",return_value={"reply":"标题","ops":[change]}):
            answer=agent.chat(self.pid,{"message":"标题 18 号"})["agent_msg"]
        current={**self.p,"title":"稍后修改"}
        P.save(self.pid,current)
        with self.assertRaises(ValueError):
            agent.apply_ops(self.pid,{"msg_id":answer["id"]})
        self.assertEqual(P.load(self.pid),current)

    def test_title_preview(self):
        import title_preview
        row={"text":"分镜示例","start":0,"end":1.5,"y":150,"preset":"瑞士红条","anim_in":"弹入","anim_out":"渐隐"}
        payload=title_preview.dialogue({**row,"size":18},640,360,str)
        self.assertIn("分镜示例",payload)
        self.assertIn("fscx",payload)
        self.assertNotEqual(payload,title_preview.dialogue({**row,"size":21},640,360,str))
        self.assertNotIn("fscx",title_preview.dialogue({**row,"anim_in":"none"},640,360,str))

    def test_more_controls(self):
        commands=[{"op":"set_title","id":"L1","text":"方法"},
                  {"op":"set_sticker","id":"L1","name":"划重点","pos":"bl"},
                  {"op":"switch_track","track":"sfx","enabled":False}]
        result=agent.apply_ops(self.pid,{"ops":commands})
        line=P._script(self.pid,self.p)["lines"][0]
        self.assertEqual(line["visual"]["title"]["text"],"方法")
        self.assertEqual(line["sticker"]["pos"],"bl")
        self.assertIn("sfx",P.load(self.pid)["track_mutes"])
        agent.undo(self.pid,{"undo_id":result["undo_id"]})
        self.assertEqual(P.load(self.pid),self.p)
        self.assertEqual(P._script(self.pid,self.p),self.doc)

    def test_agent_package_and_flags(self):
        import project_controls as settings
        op={"op":"update_project","pip_on_broll":False,"motion_transparent":True,"style":"swiss",
            "packaging":"od-tutorial","video_type":"tutorial","bgm_volume":.35,
            "pkg_over":{"chapter":{"transition":["叠化","模糊"]},"titles":{"anim_in":"弹入","preset":"瑞士红条"}}}
        patch=settings.patch_settings(P,self.p,op)
        self.assertTrue(patch["pip_on_broll_forced"] and patch["style_custom"] and patch["bgm_volume_custom"])
        for bad in ({"pip_on_broll":"false"},{"bgm_volume":2},{"aspect":"3:5"},{"style":"../"},
                    {"pkg_over":{"titles":{"anim_in":"无此动画"}}},{"pkg_over":{"titles":{"preset":"无此样式"}}}):
            with self.assertRaises(ValueError):
                settings.patch_settings(P,self.p,{**op,**bad})

    def test_titles(self):
        import native_titles as titles
        import pyJianYingDraft as d
        from compile import PK as pk
        tl={"captions":{},"titles":[{"text":"标题"},{"text":"关键词","kw":True}],"overlays":[],
            "aroll":{},"sfx_auto":{},"duration":120}
        over={"titles":{"size":21,"anim_in":"none","anim_out":"渐隐"}}
        P.apply_packaging(tl,{**self.p,"pkg_over":over},self.doc,[],False)
        a,b=tl["titles"]
        self.assertEqual(a["size"],21)
        self.assertNotIn("size",b)
        self.assertNotIn("anim_in",b)
        seg=titles.title_segment("标题",d.Timerange(0,1500000),a["preset"],150,settings=a)
        pk.style_title(seg,a,(1920,1080))
        self.assertEqual(seg.style.size,21)
        self.assertFalse(seg.animations_instance.get_animation_trange("in"))
        self.assertTrue(seg.animations_instance.get_animation_trange("out"))
        both={**a,"anim_in":"弹入"}
        seg=titles.title_segment("标题",d.Timerange(0,1500000),a["preset"],150,settings=both)
        pk.style_title(seg,both,(1920,1080))
        self.assertTrue(seg.animations_instance.get_animation_trange("in"))

    def test_chapter_rule(self):
        import chapter_policy as cp
        for kind in ("tutorial","vlog","explainer"):
            for length in (60,180,180.01,250):
                self.assertEqual(cp.enabled({**self.p,"video_type":kind},self.doc,length),kind=="tutorial" and length>180)
        self.assertFalse(cp.enabled({**self.p,"pkg_over":{"chapter":{"style":"none"}}},self.doc,220))
        self.assertTrue(cp.enabled({**self.p,"pkg_over":{"chapter":{"style":"top-bar"}}},self.doc,30))
        self.assertTrue(cp.plan({**self.doc,"target_duration":"4分钟"},"tutorial")["chapter_bar"]["enabled"])
        self.assertFalse(cp.plan({**self.doc,"target_duration":80},"tutorial")["chapter_bar"]["enabled"])

    def test_full_duration(self):
        P.jsave(self.root/"script.json",{**self.doc,"motion_shots":[]})
        P.jsave(self.work/"transcript_cut.json",{"segments":[]})
        def snapshot(name,style,aspect,data,dest):
            from PIL import Image
            img=Image.new("RGBA",(1920,1080))
            img.paste("white",(0,0,1920,60))
            img.paste("white",(0,990,1920,1050))
            img.save(dest)
        with patch.object(P,"snapshot_layout",side_effect=snapshot) as draw:
            for stage in (P.stage_layouts,P.stage_broll,P.stage_timeline):
                stage(self.pid,{"log":[]})
            def times():
                return [(o["start"],o["end"]) for o in P.jload(self.work/"timeline.json")["overlays"] if o["track"]=="章节条"]
            self.assertEqual(times(),[(0,60.5),(60.5,181)])
            from window_art import center
            cfg=P.jload(self.work/"timeline.json")["aroll"]["pip"]
            self.assertGreaterEqual(center({**cfg,"corner":"tr","margin_px":12},(1920,1080),220,280)[1]-140,90)
            from PIL import Image
            with Image.open(self.work/"layouts"/"chapter_1.png") as img:
                self.assertEqual(img.getchannel("A").getbbox(),(0,0,1920,60))
            (self.work/"layouts"/"chapter_1.png").unlink()
            P.stage_timeline(self.pid,{"log":[]})
            self.assertEqual(times(),[(0,60.5),(60.5,181)])
            self.assertGreaterEqual(draw.call_count,3)
            P.save(self.pid,{**self.p,"video_type":"vlog"})
            P.stage_timeline(self.pid,{"log":[]})
            self.assertEqual(times(),[])


if __name__=="__main__":
    unittest.main()
