"""Render time ranges on local synthetic media and compile only into a disposable draft folder."""
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"),str(ROOT/"engine"),str(ROOT/"motion/tools")]
import pipeline as P
import compile as compiler


def test_render():
    with tempfile.TemporaryDirectory() as d, patch.object(P,"PROJECTS",Path(d)), patch.object(compiler,"DRAFTS",d):
        root = Path(d)/"project"
        work,raw = root/"work",root/"raw"
        work.mkdir(parents=True)
        raw.mkdir()
        Image.new("RGB",(640,360),"#486579").save(raw/"book.png")
        P.sh(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=640x360:rate=30",
              "-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t","7","-c:v","libx264","-c:a","aac",str(raw/"take.mp4")])
        P.jsave(root/"project.json",{"id":"project","script":"script.json","aroll":"take.mp4",
                  "title":"本地轨道测试","aspect":"16x9","style_custom":False,"packaging":"od-tutorial","mode":"talking"})
        P.jsave(work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":6}]})
        P.jsave(work/"captions.json",{"captions":[]})
        P.jsave(work/"transcript_cut.json",{"segments":[]})
        lines=[{"id":f"L{i}","text":"阅读练习","visual":{"type":"aroll"}} for i in range(1,5)]
        P.jsave(work/"align.json",[{"id":l["id"],"start":1.5*i,"end":1.5*i+1.3,"span_end":1.5*i+1.5}
                                   for i,l in enumerate(lines)])
        P.jsave(root/"script.json",{"lines":lines,"track_version":2,
            "materials":[{"id":"M1","from":"L1","to":"L2","source":"book.png","type":"image"}],
            "screen_shots":[{"id":"R1","from":"L3","to":"L4","source":"take.mp4","offset":1}],
            "aroll_shots":[{"id":"A1","from":"L1","to":"L2","mode":"pip","corner":"bl"}],
            "motion_shots":[{"id":"S1","from":"L1","to":"L2","mode":"inset","target":"M1",
                      "layout":"workflow-flow","data":{"title":"理解原文","nodes":[{"label":"读"},{"label":"复述"}]},
                      "events":[{"at":"L1","action":"reveal","index":1},{"at":"L2","action":"reveal","index":2}]},
                     {"id":"S2","from":"L3","to":"L4","mode":"overlay","target":"R1","layout":"screen-annotate",
                      "events":[{"at":"L3","action":"circle"},{"at":"L4","action":"arrow","label":"第二步"}]}]})
        for stage in (P.stage_layouts,P.stage_broll,P.stage_timeline,P.stage_preview):
            stage("project",{"log":[]})
        import director_review
        assert director_review.frames(P,"project",P.load("project"),0)["frames"]
        assert abs(P.media_dur(work/"preview.mp4")-6)<.15
        timeline=P.jload(work/"timeline.json")
        assert [o["clip_id"] for o in timeline["overlays"]]==["R1","M1","S1","S2"]
        # A manual window occupies the first half. Full screen recording still
        # gets an automatic window on the uncovered second half.
        assert timeline["aroll"]["pip_spans"] == [[0,3,{"corner":"bl"}],[3,6]]
        import motion_versions as versions
        def groups():
            return versions.view(P,"project",P.load("project"),P.TE.view(P,"project")["motion_shots"])
        alpha=groups()[1]["items"][0]
        proxy=versions.preview(P,"project","S2",alpha["version"])
        assert proxy.suffix==".mp4" and abs(P.media_dur(proxy)-3)<.16
        doc=P.jload(root/"script.json")
        original=doc["motion_shots"][0]
        change={**original,"data":{**original["data"],"title":"换个标题"}}
        P.TE.update(P,"project",{"act":"save","track":"motion_shots","clip":change,
                                  "revision":P.TE.view(P,"project")["revision"]})
        P.stage_layouts("project",{"log":[]})
        group=groups()[0]
        assert group["id"]=="S1"
        assert len(group["items"])==2 and group["items"][1]["selected"]
        first=group["items"][0]["version"]
        versions.choose(P,"project",{"id":"S1","version":first,"revision":group["revision"]})
        for stage in (P.stage_layouts,P.stage_broll,P.stage_timeline,P.stage_preview):
            stage("project",{"log":[]})
        timeline=P.jload(work/"timeline.json")
        assert next(s["src"] for s in timeline["overlays"] if s["clip_id"]=="S1").endswith(first)
        assert abs(P.media_dur(work/"preview.mp4")-6)<.15
        compiler.compile_timeline(timeline,name="local-test")
        draft=P.jload(Path(d)/"local-test/draft_content.json")
        assert sum(len(t["segments"]) for t in draft["tracks"] if t["type"]=="video")>=6

        assert first in P.jload(Path(d)/"local-test/Resources/onedraft-motion.json")
        assert any(v.get("path","").endswith(first) for v in draft["materials"]["videos"])
        pip = next(t for t in draft["tracks"] if t.get("name")=="口播小窗")
        assert [x["target_timerange"] for x in pip["segments"]]==[
            {"start":0,"duration":3000000},{"start":3000000,"duration":3000000}]
        assert all(x["volume"]==0 for x in pip["segments"])

        # Muting a layer must work without rewriting a clip or re-fetching its source.
        before = (root/"script.json").read_bytes()
        def switch(key, enabled):
            P.TE.update(P, "project", {"revision":P.TE.view(P,"project")["revision"],
                                     "act":"switch", "track":key, "enabled":enabled})
        switch("materials", False)
        assert P.TE.view(P,"project")["muted_clips"] == ["M1","S1"]
        with patch.object(P.TE,"_media",side_effect=AssertionError("disabled source fetched")):
            P.stage_broll("project",{"log":[]})
        P.stage_timeline("project",{"log":[]})
        assert [o["clip_id"] for o in P.jload(work/"timeline.json")["overlays"]]==["R1","S2"]
        keys = ["motion:1","screen_shots","aroll_shots","cap","aud","sfx","main"]
        for key in keys:
            switch(key, False)
        with patch.object(P,"render_layout",side_effect=AssertionError("disabled motion rendered")):
            P.stage_layouts("project",{"log":[]})
        P.stage_broll("project",{"log":[]})
        st = P.status("project")
        P.stage_timeline("project",st)
        assert not P.jload(work/"timeline.json")["overlays"]
        assert not P.jload(work/"timeline.json")["aroll"].get("pip_spans")
        try:
            with patch.object(P, "sh", side_effect=AssertionError("stale export attempted")):
                P.stage_push("project",st)
        except ValueError as e:
            assert "预览" in str(e)
        else:
            raise AssertionError("stale draft accepted")
        P.stage_preview("project",st)
        assert abs(P.media_dur(work/"preview.mp4")-6)<.15
        assert not st.get("switch_dirty")
        assert not P.jload(work/"timeline.json").get("captions")
        assert (root/"script.json").read_bytes() == before
        for key in ["materials",*keys]:
            switch(key, True)
        assert not P.load("project").get("track_mutes")
        assert (root/"script.json").read_bytes() == before


def test_package_motion():
    from playwright.sync_api import sync_playwright
    from capture import find_chrome, seek
    from render_motion import build_page

    motion = ROOT/"motion"
    cases = [
        ("od-glass", "glass-hero", {"name":"OneDraft", "tagline":"从素材开始",
                                    "features":["挑选素材","排列镜头","预览粗剪","补录旁白"]}, ".gh-n"),
        ("od-variety", "variety-pop", {"words":["没写稿？","先剪！"], "sub":"让画面讲故事"}, ".vp-w"),
        ("od-typewriter", "multi-cursor", {"lines":["拍了一天。","故事，就在素材里。"], "marks":["素材"]}, ".mc-line")]
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=find_chrome())
        try:
            for aspect in ("16x9", "9x16"):
                for pid, layout, data, selector in cases:
                    style = P.style_name({"packaging":pid})
                    fields = {**data, "cursors":[]} if layout=="multi-cursor" and aspect=="9x16" else data
                    html, duration, (w,h) = build_page(motion/"templates"/layout, motion/"styles"/(style+".css"),
                                                       aspect, fields, Path(folder)/layout)
                    page = browser.new_page(viewport={"width":w,"height":h})
                    page.goto(html.as_uri())
                    seek(page, duration - .1)
                    assert page.locator(selector).count()
                    assert page.locator(selector).evaluate_all("""nodes => nodes.every(el => {
                        const b = el.getBoundingClientRect()
                        return b.left >= 0 && b.top >= 0 && b.right <= innerWidth && b.bottom <= innerHeight
                    })"""), (pid,aspect)
                    if pid == "od-typewriter":
                        assert not page.locator(".mc-ptr:visible").count()
                        assert page.locator(".mc-cur").last.evaluate(
                            "el => getComputedStyle(el).backgroundColor") == "rgb(233, 215, 165)"
                        assert page.locator(".mc-line").last.locator(".mc-ch").filter(has_text="素").evaluate(
                            "el => getComputedStyle(el).backgroundColor") == "rgb(64, 53, 30)"
                        by_name = {**data,"cursors":[{"name":"编辑"}]}
                        html, duration, _ = build_page(motion/"templates"/layout, motion/"styles"/(style+".css"),
                                                       aspect, by_name, Path(folder)/layout)
                        page.reload()
                        seek(page, duration - .1)
                        assert page.locator(".mc-ptr:visible .mc-name").inner_text()=="编辑"
                    if pid == "od-variety":
                        assert page.locator(".vp-w").last.evaluate(
                            "el => getComputedStyle(el).color") == "rgb(255, 143, 184)"
                    page.close()
        finally:
            browser.close()


if __name__=="__main__":
    test_package_motion()
    test_render()
