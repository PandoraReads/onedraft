"""Exercise the shared presenter frame, its animation clock and actual export offline."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"), str(ROOT/"engine")]
import pipeline as P
import window_style as style


class PresenterStyle(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.enterContext(patch.object(P,"PROJECTS",self.root/"projects"))
        self.folder = P.pdir("test")
        (self.folder/"raw").mkdir(parents=True)
        self.work = self.folder/"work"
        self.work.mkdir()
        self.project = {"id":"test","title":"小窗","aspect":"16x9","mode":"talking",
                        "packaging":"od-peach","aroll":"face.mov","script":"script.json"}
        P.save("test",self.project)

    def test_catalog(self):
        presets = sorted((ROOT/"engine/presets/packaging").glob("od-*.json"))
        self.assertEqual(len(presets),20)
        for f in presets:
            cfg = json.loads(f.read_text())["pip"]
            self.assertTrue(set(style.DEFAULTS)<=set(cfg),f)
            style.validate(cfg)
            self.assertNotEqual(cfg["anim_in"],"none")
            self.assertNotEqual(cfg["anim_out"],"none")
            self.assertNotEqual(style.resolve(cfg,{},True)["corner"],"br")
            self.assertEqual(style.resolve(cfg,{},False)["corner"],cfg["corner"])

    def test_styling_and_validation(self):
        cfg = P.packaging_of(self.project)["pip"]
        self.assertEqual(style.resolve(cfg,{"corner":"bl"},True)["corner"],"bl")
        self.assertEqual(style.resolve({}, {}, False)["anim_in"],"none")
        for invalid in ({"border_color":";bad"},{"size_px":-22},{"size_px":True},{"anim_in":"x"},
                        {"round_corner":200},{"out_ms":50000},{"shadow_blur":"10"},{"corner":"xx"},
                        {"shape":[]},{"other":"bad"},None):
            with self.subTest(invalid=invalid),self.assertRaises(ValueError):
                P.delivery.update(P,"test",{"pkg_over":{"pip":invalid}})
        self.assertEqual(P.load("test"),self.project)
        P.delivery.update(P,"test",{"pkg_over":{"pip":{"shape":"roundrect","size_px":340,"shadow_opacity":0}}})
        pp=P.packaging_of(P.load("test"))["pip"]
        self.assertEqual((pp["shape"],pp["size_px"],pp["shadow_opacity"]),("roundrect",340,0))
        self.assertEqual(pp["anim_in"],cfg["anim_in"])

    def test_automatic_window_survives_track_migration(self):
        line={"id":"L1","text":"讲解","visual":{"type":"screen","need":"录屏 A"}}
        P.jsave(self.folder/"script.json",{"lines":[line]})
        P.save("test",{**self.project,"packaging":"od-night"})
        self.assertFalse(P.packaging_of(P.load("test"))["pip"]["on_broll"])
        self.assertFalse(P.TE.view(P,"test")["aroll_shots"])
        P.delivery.update(P,"test",{"pip_on_broll_forced":True,"pip_on_broll":True})
        self.assertNotIn("corner",P.TE.view(P,"test")["aroll_shots"][0])
        with self.assertRaises(ValueError):
            P.delivery.update(P,"test",{"pip_on_broll_forced":"false"})

    def test_runs_and_timing(self):
        cfg = style.resolve(P.packaging_of(self.project)["pip"],{},False)
        runs = style.runs(cfg,[[0,1],[1,2,{"corner":cfg["corner"]}],[2,3,{"corner":"tl"}],[4,6]])
        self.assertEqual([(a,b) for a,b,_ in runs],[(0,2),(2,3),(4,6)])
        for start in style.ENTER:
            for end in style.EXIT:
                for length in (.15,2.5):
                    frames = style.frames({**cfg,"anim_in":start,"anim_out":end},length)
                    times = [row[0] for row in frames]
                    self.assertEqual(times, sorted(set(times)))
                    self.assertEqual(times[0],0)
                    self.assertAlmostEqual(times[-1],length)
                    self.assertEqual(style.sample(frames,length/2)[-1],1)
                    self.assertEqual(frames[0][-1],int(start=="none"))
                    self.assertEqual(frames[-1][-1],int(end=="none"))

    def test_long_form_filter(self):
        from window_preview import render
        command = ["ffmpeg","-v","error","-f","lavfi","-i","color=black:s=64x64:d=0.1",
                   "-filter_complex","[0:v]null[out]"+" "*140000,"-map","[out]","-f","null","-"]
        render(P.sh, command, self.work)
        self.assertFalse(list(self.work.iterdir()))

    def test_static_and_portrait_geometry(self):
        import window_art
        from window_preview import compose
        base=style.resolve({},{"corner":"bc","border_px":0,"shadow_opacity":0},True)
        self.assertEqual(window_art.frame_asset(self.work,base,300,400),(None,0))
        self.assertEqual(window_art.center(base,(1080,1920),300,400),(540,1920*.84-200))
        layers,files,_,_=compose("s","f",base,[[0,1],[1,2,{"corner":"tl"}]],
                                 (1080,1920),(720,1280),3,True,self.work,2)
        self.assertFalse(files)
        self.assertIn("split=2"," ".join(layers))
        self.assertNotIn("fade="," ".join(layers))

    @staticmethod
    def keys(clip, prop="KFTypeAlpha"):
        return next(k["keyframe_list"] for k in clip["common_keyframes"] if k["property_type"]==prop)

    def assert_matched(self,video,rim):
        self.assertEqual(video["target_timerange"],rim["target_timerange"])
        for prop in ("KFTypeAlpha","KFTypePositionX","KFTypePositionY","KFTypeScaleX"):
            def times(seg):
                src=seg["source_timerange"]
                keys=self.keys(seg,prop)
                self.assertEqual(keys[0]["time_offset"],src["start"])
                self.assertEqual(keys[-1]["time_offset"],src["start"]+src["duration"])
                return [round((kf["time_offset"]-src["start"])/seg["speed"]) for kf in keys]
            self.assertEqual(times(video),times(rim))
        self.assertEqual([k["values"] for k in self.keys(video)],[k["values"] for k in self.keys(rim)])

    def test_source_clock_at_trimmed_and_retimed_windows(self):
        import compile as compiler
        from narration_guard import check_draft
        src=self.folder/"raw"/"speaker.mov"
        subprocess.check_call(["ffmpeg","-v","error","-f","lavfi","-i",
            "color=0x203870:s=160x90:d=38:r=30","-c:v","libx264",str(src)])
        cfg={"anim_in":"drop","anim_out":"fade","in_ms":420,"out_ms":210,"shadow_opacity":20}
        import pyJianYingDraft as jy
        from window_art import presenter_segment
        hold=presenter_segment(jy.VideoMaterial(str(src)),cfg,(1920,1080),
            jy.Timerange(14000000,3000000),jy.Timerange(5000000,3000000),0,16.92,self.root)
        for layer in hold:
            self.assertFalse(layer.common_keyframes)
            self.assertEqual(layer.clip_settings.alpha,1)
        cuts=[{"src_start":8.97,"src_end":25.89},{"src_start":29.02,"src_end":35.02,"speed":1.5}]
        ar={"src":str(src),"cuts":cuts,"pip":cfg,"look":None,"audio_prep":False,
            "pip_spans":[[0,16.92],[16.92,20.92,{"corner":"tl"}]]}
        with patch.object(compiler,"DRAFTS",str(self.root)):
            name=compiler.compile_timeline({"canvas":"16x9","aroll":ar},name="clock")
        doc=P.jload(self.root/name/"draft_content.json")
        tracks={t["name"]:t["segments"] for t in doc["tracks"]}
        from window_timing import check
        plan={"aroll":ar}
        check_draft(ar,doc["tracks"])
        check(plan,doc)
        for person,rim in zip(tracks["口播小窗"],tracks["小窗装饰"],strict=True):
            self.assert_matched(person,rim)
        alpha=self.keys(tracks["口播小窗"][0])
        self.assertEqual([(k["time_offset"],k["values"][0]) for k in alpha[-2:]],
                         [(25680000,1),(25890000,0)])
        self.assertEqual(self.keys(tracks["口播小窗"][1])[-2]["time_offset"],34705000)
        self.assertEqual(self.keys(tracks["小窗装饰"][1])[-2]["time_offset"],3790000)
        self.assertTrue(all(v["path"]==str(src) for v in doc["materials"]["videos"] if v["type"]=="video"))
        self.assertFalse(list((self.root/name).rglob("*.mov")))
        for fault in ("offset","drift","hidden","missing","nomask"):
            with self.subTest(fault=fault),self.assertRaisesRegex(ValueError,r"小窗.*秒"):
                bad=json.loads(json.dumps(doc))
                layers={t["name"]:t["segments"] for t in bad["tracks"]}
                person=layers["口播小窗"][0]
                rim=layers["小窗装饰"][0]
                if fault=="offset":
                    for k in self.keys(person):
                        k["time_offset"]-=8970000
                elif fault=="drift":
                    self.keys(rim)[-2]["time_offset"]-=900000
                elif fault=="hidden":
                    for s in (person,rim):
                        self.keys(s)[-2]["values"]=[0]
                elif fault=="missing":
                    layers["小窗装饰"].pop(0)
                else:
                    person["extra_material_refs"]=[]
                check(plan,bad)

    def test_all_animation_pairs_at_source_offsets(self):
        import compile as compiler
        import delivery_guard
        src=self.folder/"raw"/"presenter.mp4"
        subprocess.check_call(["ffmpeg","-v","error","-f","lavfi","-i",
            "color=teal:s=160x90:d=16:r=30","-c:v","libx264",str(src)])
        variants=[{"anim_in":i,"anim_out":o,"in_ms":510,"out_ms":300}
                  for i in style.ENTER for o in style.EXIT]
        spans=[[n*.25,(n+1)*.25,cfg] for n,cfg in enumerate(variants)]
        plan={"canvas":"9x16","duration":9,"aroll":{"src":str(src),"look":None,
            "cuts":[{"src_start":1.3,"src_end":12.55,"speed":1.25}],
            "audio_prep":False,"pip_spans":spans}}
        with patch.object(compiler,"DRAFTS",str(self.root)):
            name=compiler.compile_timeline(plan,name="variants")
        draft=self.root/name/"draft_content.json"
        doc=P.jload(draft)
        tracks={t["name"]:t["segments"] for t in doc["tracks"]}
        self.assertEqual(len(tracks["口播小窗"]),len(variants))
        self.assertNotIn("小窗装饰",tracks)
        self.assertEqual(delivery_guard.receipt("草稿："+name,plan,self.root),name)
        for key in self.keys(tracks["口播小窗"][-1]):
            key["time_offset"]=0
        P.jsave(draft,doc)
        with self.assertRaisesRegex(ValueError,"小窗.*秒"):
            delivery_guard.receipt("草稿："+name,plan,self.root)

    def test_other_source_and_gaps(self):
        import compile as compiler
        import numpy as np
        src = self.folder/"raw"/"face.mov"
        subprocess.check_call(["ffmpeg","-v","error","-f","lavfi","-i","color=0x164562:s=640x360:r=30:d=5",
            "-f","lavfi","-i","anullsrc=r=44100:cl=mono:d=5","-c:v","libx264","-c:a","pcm_s16le",str(src)])
        P.jsave(self.work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":5}]})
        P.jsave(self.work/"captions.json",{"captions":[]})
        P.jsave(self.work/"transcript_cut.json",{"segments":[]})
        lines = [{"id":f"L{n}","text":"口播"} for n in range(5)]
        P.jsave(self.folder/"script.json",{"lines":lines,"track_version":2,"aroll_shots":[
            {"id":"A0","from":"L0","to":"L0","mode":"pip"},
            {"id":"A2","from":"L2","to":"L2","mode":"pip","source":src.name,"corner":"tr"},
            {"id":"A4","from":"L4","to":"L4","mode":"pip"}]})
        P.jsave(self.work/"align.json",[{"id":l["id"],"start":i,"end":i+.9,"span_end":i+1}
                                         for i,l in enumerate(lines)])
        cfg = {"corner":"tl","size_px":360,"shape":"circle","border_px":12,"border_color":"#ff1717",
               "shadow_opacity":0,"anim_in":"slide","anim_out":"shrink","in_ms":400,"out_ms":360}
        P.delivery.update(P,"test",{"pkg_over":{"pip":cfg}})
        for stage in (P.stage_layouts,P.stage_broll,P.stage_timeline):
            stage("test",{"log":[]})
        tl=P.jload(self.work/"timeline.json")
        self.assertEqual(tl["aroll"]["pip_spans"],[[0,1],[4,5]])
        self.assertEqual(tl["overlays"][0]["presenter"]["corner"],"tr")
        P.stage_preview("test",{"log":[]})
        data=subprocess.check_output(["ffmpeg","-v","error","-i",str(self.work/"preview.mp4"),
            "-pix_fmt","rgb24","-f","rawvideo","-"])
        frames=np.frombuffer(data,dtype=np.uint8).reshape(-1,360,640,3)
        for n in range(5):
            def red(i):
                pixels=frames[n*30+i,:200,420:] if n==2 else frames[n*30+i,:200,:220]
                return ((pixels[:,:,0]>145)&(pixels[:,:,1]<85)).sum()
            if n%2:
                self.assertLess(red(15),20)
            else:
                self.assertGreater(red(15),500)
                self.assertLess(red(1),red(15)*.45)
                self.assertLess(red(28),red(15)*.45)
        with patch.object(compiler,"DRAFTS",str(self.root)):
            name=compiler.compile_timeline(tl,name="window")
        tracks = {t["name"]:t["segments"] for t in P.jload(self.root/name/"draft_content.json")["tracks"]}
        clip=tracks["口播小窗素材"][0]
        self.assertEqual(clip["target_timerange"],{"start":2000000,"duration":1000000})
        self.assert_matched(clip,tracks["小窗素材装饰"][0])
        self.assertEqual(clip["volume"],0)

    def test_separate_camera_in_desktop_data_directory(self):
        self.enterContext(patch.object(P.OP, "DATA_ROOT", self.root.resolve()))
        for name, size in (("face.mov", "640x360"), ("camera.mov", "240x320")):
            subprocess.check_call(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=blue:s={size}:r=30:d=2",
                "-f", "lavfi", "-i", "sine=frequency=400:sample_rate=48000:duration=2", "-c:v", "libx264", "-c:a", "pcm_s16le",
                str(self.folder/"raw"/name)])
        P.save("test", {**self.project, "mode":"screencast", "camera":"camera.mov", "script":""})
        P.jsave(self.work/"roughcut.json", {"cuts":[{"src_start":0, "src_end":2}]})
        P.jsave(self.work/"captions.json", {"captions":[]})
        P.jsave(self.work/"transcript_cut.json", {"segments":[]})
        P.stage_timeline("test", {"log":[]})
        tl = P.jload(self.work/"timeline.json")
        self.assertEqual(tl["aroll"]["pip_src"], "projects/test/raw/camera.mov")
        with patch.object(P, "media_dims", wraps=P.media_dims) as probe:
            P.stage_preview("test", {"log":[]})
        self.assertIn((self.folder/"raw"/"camera.mov").resolve(),
                      [Path(call.args[0]).resolve() for call in probe.call_args_list])

    def test_preview_and_mask_in_draft(self):
        import compile as compiler
        import audio_prep
        from narration_guard import check_draft
        self.enterContext(patch.object(audio_prep,"ROOT" if hasattr(audio_prep,"ROOT") else "WORK",str(self.root)))
        src = self.folder/"raw"/"face.mov"
        subprocess.check_call(["ffmpeg","-v","error","-f","lavfi","-i","color=0x164562:s=640x360:r=30:d=3",
            "-f","lavfi","-i","anullsrc=r=44100:cl=mono:d=3","-c:v","libx264","-c:a","pcm_s16le",str(src)])
        P.jsave(self.work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":.4},{"src_start":.6,"src_end":1.5},
                                                     {"src_start":1.6,"src_end":2.8}]})
        P.jsave(self.work/"captions.json",{"captions":[]})
        P.jsave(self.work/"transcript_cut.json",{"segments":[]})
        P.jsave(self.folder/"script.json",{"lines":[{"id":"L1","text":"测试"}]})
        P.jsave(self.work/"align.json",[{"id":"L1","start":0,"end":2.5,"span_end":2.5}])
        change={"corner":"tl","size_px":360,"round_corner":26,"shape":"roundrect","border_px":12,
                "border_color":"#ff1717","shadow_opacity":65,"anim_in":"pop","anim_out":"sink",
                "in_ms":600,"out_ms":320}
        P.delivery.update(P,"test",{"pkg_over":{"pip":change}})
        with patch.object(P.switches,"output",side_effect=lambda p,t:{**t,"aroll":{**t["aroll"],
                    "pip_spans":[[.2,1.3],[1.3,2.25]]}}):
            P.stage_timeline("test",{"log":[]})
        tl=P.jload(self.work/"timeline.json")
        self.assertEqual(tl["aroll"]["pip"]["border_color"],"#ff1717")
        P.stage_preview("test",{"log":[]})
        import numpy as np
        data=subprocess.check_output(["ffmpeg","-v","error","-i",str(self.work/"preview.mp4"),
            "-pix_fmt","rgb24","-f","rawvideo","-"])
        frames=np.frombuffer(data,dtype=np.uint8).reshape(-1,360,640,3)
        def red(i):
            pixels=frames[i,:200,:220]
            return ((pixels[:,:,0]>145)&(pixels[:,:,1]<85)).sum()
        self.assertLess(red(3),20)
        self.assertGreater(red(30),500)
        self.assertLess(red(7),red(30))
        self.assertGreater(red(39),red(30)*.85)
        self.assertLess(red(71),20)
        self.assertLess(frames[30,142,60,2],frames[30,190,60,2])
        with patch.object(compiler,"DRAFTS",str(self.root)):
            name=compiler.compile_timeline(tl,name="window")
        draft=P.jload(self.root/name/"draft_content.json")
        tracks = {t["name"]:t["segments"] for t in draft["tracks"]}
        check_draft(tl["aroll"],draft["tracks"])
        clips=tracks["口播小窗"]
        trim=tracks["小窗装饰"]
        self.assertEqual(len(clips),3)
        self.assertEqual([c["target_timerange"] for c in clips],[
            {"start":200000,"duration":200000},{"start":400000,"duration":900000},
            {"start":1300000,"duration":950000}])
        self.assertEqual([c["source_timerange"]["start"] for c in clips],[200000,600000,1600000])
        self.assertEqual([c["volume"] for c in clips],[0]*3)
        masks={m["id"] for m in draft["materials"]["common_mask"]}
        for video,frame in zip(clips,trim,strict=True):
            self.assertTrue(masks.intersection(video["extra_material_refs"]))
            self.assert_matched(video,frame)
        def alpha(clip):
            return next(k["keyframe_list"] for k in clip["common_keyframes"] if k["property_type"]=="KFTypeAlpha")
        self.assertEqual(alpha(clips[0])[0]["values"][0],0)
        self.assertAlmostEqual(alpha(clips[0])[-1]["values"][0],alpha(clips[1])[0]["values"][0])
        self.assertEqual(alpha(clips[2])[-1]["values"][0],0)
        self.assertTrue(any(v["path"].endswith(".png") for v in draft["materials"]["videos"]))


if __name__=="__main__":
    unittest.main()
