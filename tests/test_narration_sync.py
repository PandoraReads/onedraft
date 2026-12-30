"""Exercise the real audio clock, subtitle boundaries and camera tracks, offline."""
from pathlib import Path
import array
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "workbench"), str(ROOT / "engine")]
import pipeline as P
import audio_prep


def ff(*args):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", *map(str, args)])


class Narration(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.enterContext(patch.object(P, "PROJECTS", self.root))
        self.enterContext(patch.object(audio_prep, "ROOT" if hasattr(audio_prep,"ROOT") else "WORK", str(self.root)))
        self.work = P.W("p")
        self.work.mkdir(parents=True,exist_ok=True)
        self.project = {"id":"p","title":"检查","mode":"talking","aspect":"9x16","packaging":"od-watercolor",
                        "script":"script.json","aroll":"take.mov"}
        P.save("p", self.project)

    def test_delayed_mov_audio(self):
        src = self.root / "late.mov"
        ff("-f","lavfi","-i","color=s=160x90:r=30:d=3",
           "-itsoffset","0.74","-f","lavfi","-i","sine=frequency=780:duration=2",
           "-c:v","libx264","-c:a","pcm_s16le",src)
        for preset in ({"denoise":"light","loudnorm":-16},{"loudnorm":-16}):
            out = audio_prep.prepare(str(src),preset)
            samples = array.array('h',ff("-i",out,"-ar",8000,"-ac",1,"-f","s16le","-"))
            start = next(i for i,x in enumerate(samples) if abs(x)>800)
            self.assertAlmostEqual(start/8000,.74,delta=.01)
            self.assertAlmostEqual(P.audio_late_start(out),0,delta=.001)
            self.assertAlmostEqual(len(samples)/8000,2.74,delta=.04)

    def test_detect_lost_stream_offset_in_prepared_audio(self):
        from narration_guard import check_prepared, check_preview
        src, broken = self.root/"offset.mov", self.root/"stripped.wav"
        ff("-f","lavfi","-i","color=s=160x90:r=30:d=3","-itsoffset","0.74","-f","lavfi","-i",
           "sine=frequency=780:duration=2","-c:v","libx264","-c:a","pcm_s16le",src)
        ff("-i",src,"-vn","-c:a","pcm_s16le",broken)
        check_prepared(src,audio_prep.prepare(str(src),{"denoise":"light"}))
        with self.assertRaisesRegex(ValueError,"音画"):
            check_prepared(src,broken)
        with self.assertRaisesRegex(ValueError,"音画"):
            check_preview(src)

    def test_same_source_window_follows_speed_and_one_cut_clock(self):
        from narration_guard import check_draft
        def track(label, start, source, speed, length):
            return {"name":label, "segments":[{"target_timerange":{"start":start,"duration":length},
                    "source_timerange":{"start":source,"duration":int(length*speed)}, "speed":speed}]}
        base = {"roughcut":"cuts.json"}
        pair = [track(label,0,500000,1.25,2000000) for label in ("口播","口播声音")]
        check_draft(base,[*pair,track("口播小窗",400000,1000000,1.25,900000)])
        for bad in (track("口播小窗",400000,1150000,1.25,900000),
                    track("口播小窗",400000,1000000,1,900000),
                    track("口播小窗",2400000,3500000,1.25,900000)):
            with self.assertRaisesRegex(ValueError,"小窗音画"):
                check_draft(base,[*pair,bad])
            check_draft({**base,"pip_src":"other.mov"},[*pair,bad])
        with self.assertRaisesRegex(ValueError,"剪点重复"):
            check_draft(base,[*pair,pair[1]])

    def test_stream_guard_rejects_truncated_preview(self):
        import narration_guard as guard
        def media(start,seconds):
            return {"streams":[{"codec_type":"video","duration":"4","start_time":"0"},
                               {"codec_type":"audio","duration":str(seconds),"start_time":str(start)}]}
        with patch.object(guard,"_probe",return_value=media(0,3.75)), self.assertRaisesRegex(ValueError,"时长"):
            guard.check_preview("broken.mp4")
        with patch.object(guard,"_probe",return_value=media(.2,4)), self.assertRaisesRegex(ValueError,"零开始"):
            guard.check_prepared("video.mov","audio.m4a")
        with self.assertRaisesRegex(ValueError,"时间戳"):
            guard.check_preview(self.root/"missing.mp4")

    def test_local_thumbnail(self):
        import motion_versions
        raw = self.work.parent/"raw"
        raw.mkdir()
        src = raw/"take.mov"
        ff("-f","lavfi","-i","color=gray:s=90x160:r=30:d=0.25","-c:v","libx264",src)
        image = motion_versions.poster(P,"p",src.name,raw=True)
        self.assertEqual(image.read_bytes()[:2],b"\xff\xd8")
        with patch.object(subprocess,"run",side_effect=AssertionError("decoded twice")):
            self.assertEqual(image,motion_versions.poster(P,"p",src.name,raw=True))
        for key in ("../take.mov","../project.json","missing.mov"):
            with self.assertRaises(ValueError):
                motion_versions.poster(P,"p",key,raw=True)

    def test_cut_and_draft_use_the_same_clock(self):
        import compile as compiler
        raw = self.work.parent/"raw"
        raw.mkdir()
        src = raw/"take.mov"
        # A flash and an audible pulse share a source timestamp. Both are cut twice.
        ff("-f","lavfi","-i","color=black:s=180x320:d=4:r=30,"
           "drawbox=c=white:t=fill:enable='between(mod(t,2),0.74,1.08)'",
           "-itsoffset","0.74","-f","lavfi","-i",
           "aevalsrc='if(lt(mod(t,2),0.34),0.1*sin(2*PI*700*t),0)':s=44100:d=3",
           "-c:v","libx264","-c:a","pcm_s16le",src)
        P.jsave(self.work/"roughcut.json",{"cuts":[{"src_start":.2,"src_end":1.4},{"src_start":2.2,"src_end":3.4}]})
        P.jsave(self.work/"captions.json",{"captions":[]})
        P.jsave(self.work/"transcript_cut.json",{"segments":[]})
        P.jsave(self.work.parent/"script.json",{"lines":[{"id":"L1","text":"测试","camera":"push_in"}]})
        P.jsave(self.work/"align.json",[{"id":"L1","start":.12,"end":2.2,"span_end":2.4}])
        st = {"log":[]}
        P.stage_timeline("p",st)
        P.stage_preview("p",st)
        preview = self.work/"preview.mp4"
        video = ff("-i",preview,"-vf","scale=1:1","-pix_fmt","gray","-f","rawvideo","-")
        audio = array.array("h",ff("-i",preview,"-ac",1,"-ar",8000,"-f","s16le","-"))
        for cut in (0,1.2):
            sound = next(i for i,v in enumerate(audio) if i>=cut*8000 and abs(v)>600)/8000
            flash = next(i for i,v in enumerate(video) if i>=cut*30 and v>160)/30
            self.assertAlmostEqual(sound,cut+.54,delta=.012)
            self.assertLess(abs(sound-flash),.035)
        timeline=P.jload(self.work/"timeline.json")
        with patch.object(compiler,"DRAFTS",str(self.root)):
            name=compiler.compile_timeline(timeline,name="clock-test")
        draft=P.jload(self.root/name/"draft_content.json")
        tracks={t["name"]:t["segments"] for t in draft["tracks"]}
        for key in ("source_timerange","target_timerange"):
            self.assertEqual([x[key] for x in tracks["口播"]],[x[key] for x in tracks["口播声音"]])
        cams=[x for x in tracks["口播"] if x.get("common_keyframes")]
        self.assertEqual(cams[0]["target_timerange"]["start"],120000)
        self.assertEqual(len(cams),2)
        import delivery_guard
        from narration_guard import check_draft
        check_draft(timeline["aroll"],draft["tracks"])
        altered = [{**t, "segments":[{**seg,"source_timerange":{**seg["source_timerange"],
                     "start":seg["source_timerange"]["start"]+740000}} if i==1 else seg
                     for i,seg in enumerate(t["segments"])]} if t["name"]=="口播声音" else t
                   for t in draft["tracks"]]
        with self.assertRaisesRegex(ValueError,"音画"):
            check_draft(timeline["aroll"],altered)
        with self.assertRaisesRegex(ValueError,"音画"):
            check_draft(timeline["aroll"],[t for t in draft["tracks"] if t["name"]!="口播声音"])
        P.jsave(self.root/name/"draft_content.json",{**draft,"tracks":altered})
        with self.assertRaisesRegex(ValueError,"音画"):
            delivery_guard.receipt("草稿："+name,timeline,self.root)
        check_draft({**timeline["aroll"],"volume":0},altered)
        check_draft({**timeline["aroll"],"audio_prep":False},[{"name":"口播","segments":tracks["口播"]}])

    def test_independent_caption_animations_in_draft(self):
        import track_engine
        import compile as compiler
        raw = self.work.parent/"raw"
        raw.mkdir()
        ff("-f","lavfi","-i","color=black:s=180x320:d=3:r=30",
           "-f","lavfi","-i","anullsrc=r=44100:cl=mono:d=3","-c:v","libx264","-c:a","pcm_s16le",raw/"take.mov")
        P.save("p",{**self.project,"bilingual":{"enabled":True}})
        caps = [{"text":"原句","start":0,"end":.22},{"text":"解释","start":.5,"end":2.5}]
        P.jsave(self.work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":3}]})
        P.jsave(self.work/"captions.json",{"captions":caps})
        P.jsave(self.work/"captions_bi.json",{"langs":{"English":{"items":[
            {"src":"原句","text":"Original"},{"src":"解释","text":"Explanation"}]}}})
        P.jsave(self.work/"transcript_cut.json",{"segments":[]})
        P.jsave(self.work.parent/"script.json",{"lines":[{"id":"L1","text":"原句解释",
              "keywords":["原句","解释"],"kw_fx":{"原句":{"dur":.8,"anim_in":"弹入"}},
              "visual":{"type":"aroll","title":{"text":"讲解"}}}]})
        P.jsave(self.work/"align.json",[{"id":"L1","start":0,"end":2.5,"span_end":3}])
        def apply(track,scope,fx,index=0):
            track_engine.update(P,"p",{"act":"text_fx","scope":scope,"track":track,"index":index,
                "revision":track_engine.view(P,"p")["revision"],"value":fx})
        apply("cap","all",{"anim_in":"渐显","anim_loop":"VHS","anim_out":"渐隐"})
        apply("cap","one",{},1)
        apply("cap2","all",{"anim_in":"弹入"})
        track_engine.update(P,"p",{"act":"text_fx","track":"kw","scope":"all","id":"L1","word":"解释",
            "revision":track_engine.view(P,"p")["revision"],"value":{"anim_loop":"VHS"}})
        P.stage_timeline("p",{"log":[]})
        with patch.object(compiler,"DRAFTS",str(self.root)):
            name=compiler.compile_timeline(P.jload(self.work/"timeline.json"),name="text-test")
        data=P.jload(self.root/name/"draft_content.json")
        animations={x["id"]:x["animations"] for x in data["materials"]["material_animations"]}
        def exported(label):
            segments=next(t["segments"] for t in data["tracks"] if t["name"]==label)
            return [[r["name"] for ref in s["extra_material_refs"] for r in animations.get(ref,[])] for s in segments]
        self.assertEqual(exported("字幕"),[["渐显","渐隐","VHS"],[]])
        self.assertEqual(exported("译文字幕"),[["弹入"],["弹入"]])
        self.assertEqual(exported("关键词"),[["VHS"],["VHS"]])
        self.assertEqual(len(exported("标题")),1)
        words=[t for t in P.jload(self.work/"timeline.json")["titles"] if t.get("kw")]
        self.assertEqual([x["text"] for x in words],["原句","解释"])
        self.assertAlmostEqual(words[0]["end"]-words[0]["start"],.8)
        self.assertLessEqual(words[0]["end"],words[1]["start"])

    def captions(self,raw,lines=(),punct=None):
        tokens = [{"t":c,"start":i*.2} for i,c in enumerate(raw)]
        P.jsave(self.work/"transcript_cut.json",{"segments":[{"tokens":tokens,"text_punct":punct}]})
        P.jsave(self.work.parent/"script.json",{"lines":[{"id":f"L{i}","text":x} for i,x in enumerate(lines)]})
        P.stage_captions("p",{})
        return P.jload(self.work/"captions.json")["captions"]

    def test_script_edges(self):
        raw = "文科生学 A I 编程先别急着背语法你真正要练的是把需求说清楚"
        caps = self.captions(raw,["文科生学 AI 编程，先别急着背语法。","你真正要练的，是把需求说清楚。"])
        self.assertEqual([x["text"] for x in caps],["文科生学 AI 编程","先别急着背语法","你真正要练的","是把需求说清楚"])
        self.assertEqual(caps[2]["start"],round(raw.index("你")*.2,2))
        self.assertEqual(caps[1]["end"],caps[2]["start"])

    def test_no_script_and_ad_lib(self):
        caps = self.captions("用 AI 做个实验然后我换个办法",["没有读到这段台词"],"用AI做个实验。然后我换个办法！")
        self.assertEqual([x["text"] for x in caps],["用 AI 做个实验","然后我换个办法！"])
        caps = self.captions("快来看这是另一句话",["快来看。","这是另一句话。"])
        self.assertEqual(caps[0]["text"],"快来看")

    def test_fit_and_keep_words(self):
        raw = "今天来试试这个特别好用的编程工具到底能不能解决问题"
        caps = self.captions(raw)
        self.assertEqual("".join(x["text"] for x in caps),raw)
        self.assertTrue(all(len(x["text"])<=12 for x in caps))
        self.assertTrue(all(x["start"]<x["end"]<=y["start"] for x,y in zip(caps,caps[1:])))
        caps = self.captions("实测"+'X'*44+"工具")
        self.assertTrue(all(len(x["text"])<=18 for x in caps))

    def test_translation_follows_text(self):
        P.jsave(self.work/"captions.json",{"captions":[{"start":0,"end":1,"text":"第一段"},
                                                    {"start":1,"end":2,"text":"第二句"}]})
        P.jsave(self.work/"captions_bi.json",{"langs":{"en":{"items":[{"src":"第二句","text":"Second","manual":True}]}}})
        p = {**self.project,"bilingual":{"enabled":True,"lang":"en"}}
        bi = P.bilingual_view("p",p)
        self.assertEqual(bi["items"][1]["text"],"Second")
        self.assertTrue(bi["items"][1]["manual"])
        self.assertEqual(bi["stale_count"],1)
        P.save("p",p)
        with patch.object(P,"_translate_caption_pairs",return_value={0:"First"}) as translate:
            result = P.captions_bilingual_act("p",{"act":"sync"})
        self.assertEqual(translate.call_args.args[-1],[(0,"第一段")])
        self.assertEqual([row["text"] for row in result["items"]],["First","Second"])
        self.assertTrue(result["items"][1]["manual"])

    def test_stale_translation(self):
        P.jsave(self.work/"captions.json",{"captions":[{"start":0,"end":1,"text":"第二句"}]})
        P.jsave(self.work/"captions_bi.json",{"langs":{"en":{"items":[{"src":"第一句","text":"First","manual":True}]}}})
        p = {**self.project,"bilingual":{"enabled":True,"lang":"en"}}
        tl = {"captions":{}}
        P._apply_bilingual_to_tl(tl,"p",p)
        self.assertNotIn("captions_bi",tl)
        self.assertTrue(P.bilingual_view("p",p)["items"][0]["stale"])

    def test_vertical_safe_area(self):
        with patch.object(sys,"path",[str(ROOT/"motion/tools"),*sys.path]):
            import render_motion
            tdir = ROOT/"motion/templates/compare-card"
            html = render_motion.composition_html(tdir,"9x16",1080,1920,{"_caption_safe":True},5)
            self.assertIn("data-core-height=\"1440\"",html)
            self.assertIn("--od-core-scale: 0.8",html)
            plain = render_motion.composition_html(tdir,"9x16",1080,1920,{},5)
            self.assertNotIn("--od-core-scale: 0.8",plain)

    def test_migrate_once(self):
        raw = "到了最后这里需要停下先别着急前进"
        caps = self.captions(raw,["到了最后这里需要停下。","先别着急前进。"])
        prior = {"captions":[{"start":0,"end":3.5,"text":"到了最后这里需要停下先别急着前进"}]}
        P.jsave(self.work/"captions.json",prior)
        sc = P._script("p",self.project)
        P._caption_pass("p",self.project,sc,{},refresh=True)
        updated = P.jload(self.work/"captions.json")
        self.assertEqual(updated["captions"][1]["text"],"先别急着前进")
        self.assertEqual(updated["captions"][1]["start"],caps[1]["start"])
        self.assertEqual(P.jload(next(self.work.glob("captions.before-reflow*"))),prior)
        with patch.object(P.caption_flow,"generate",side_effect=AssertionError("duplicated reflow")):
            P._caption_pass("p",self.project,sc,{},refresh=True)

    def test_pip_preview_geometry(self):
        from preview_window import filters
        chain,pos=filters({"corner":"bc","shape":"roundrect"},(1080,1920),(1080,1920),3)
        self.assertIn("crop=",chain)
        self.assertIn("scale=104:140",chain)
        self.assertIn("x=(W-w)/2",pos)
        chain,pos=filters({"corner":"tl","shape":"circle"},(1920,1080),(1280,720),3,True)
        self.assertIn("scale=120:120",chain)
        self.assertEqual(pos,"x=16:y=16")

    def test_camera(self):
        from preview_window import camera_filter
        spans = [{"start":x,"end":x+1,"mode":m} for x,m in enumerate(("punch_in","push_in","pull_out"))]
        chain = camera_filter(spans,160,90)
        frames = ff("-f","lavfi","-i","color=black:s=160x90:d=4:r=30,drawbox=x=50:y=20:w=60:h=50:color=white:t=fill",
                    "-vf",chain,"-pix_fmt","gray","-f","rawvideo","-")
        self.assertEqual(len(frames),160*90*120)
        def width(i):
            offset = (i*90+45)*160
            return sum(x>128 for x in frames[offset:offset+160])
        self.assertGreater(width(0),width(100)+6)
        self.assertGreater(width(59),width(30)+4)
        self.assertGreater(width(60),width(89)+4)

    def test_pip_overrides(self):
        from track_engine import narration_spans
        auto = [[0,4],[3,6],[6,9]]
        manual = [[2,3,{"corner":"bl"}]]
        reserved = [[2,3],[5,7]]
        p = self.project
        self.assertEqual(narration_spans(p,{},auto,reserved,manual),[[0,2],*manual,[3,5],[7,9]])
        for settings in ({"mode":"tts"},{"pip_on_broll":False},{"track_mutes":["aroll_shots"]}):
            self.assertFalse(narration_spans({**p,**settings},{},auto,[],[]))
        self.assertFalse(narration_spans(p,{"on_broll":False},auto,[],[]))
        self.assertEqual(narration_spans({**p,"pip_on_broll_forced":True},{"on_broll":False},auto,[],[]),[[0,9]])


if __name__ == "__main__":
    unittest.main()
