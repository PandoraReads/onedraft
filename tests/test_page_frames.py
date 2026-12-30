"""Read real pixels and timing from a browser, with no user project or model."""
import json
import os
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright
from test_page_resume import ROOT, AL, A, B, C, engine, document, cue
from capture import find_chrome
from render_motion import build_page


def test_pages():
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser=pw.chromium.launch(executable_path=find_chrome())
        page=browser.new_page()
        errors=[]
        page.on("pageerror", lambda e:errors.append(str(e)))
        def render(name, data, aspect="16x9", style="swiss"):
            path,duration,(w,h)=build_page(ROOT/"motion/templates"/name,
                ROOT/f"motion/styles/{style}.css",aspect,data,Path(tmp)/name)
            page.set_viewport_size({"width":w,"height":h})
            page.goto(path.as_uri())
            page.evaluate("document.fonts.ready")
            assert page.evaluate("Number(document.querySelector('#root').dataset.duration)")==duration
            assert not errors,errors

        def seek(when):
            return page.evaluate("""t=>{window.__timelines.root.seek(t,false);
                return document.querySelector('#root').dataset.current}""",when)
        def visible(css):
            return page.locator(css).evaluate_all("els=>els.map(n=>Number(getComputedStyle(n).opacity)>.8)")
        def example(name):
            return json.loads(sorted((ROOT/"motion/templates"/name/"examples").glob("*.json"))[0].read_text())

        # 同一套内容在竖版成片与 3:4 卡片中等宽等高，成片上方留 144 像素，下方留 336 像素。
        for name, selector in (("hero-stat", ".hs-num"), ("workflow-flow", ".node"),
                               ("lesson-board", ".topic"), ("transfer-board", ".topic"),
                               ("evidence-focus", ".topic")):
            def bounds(aspect):
                render(name, example(name), aspect)
                seek(2.7)
                return page.locator(selector).first.bounding_box()
            card = bounds("3x4")
            full = bounds("9x16")
            assert page.locator("#root").bounding_box() == dict(x=0, y=0, width=1080, height=1920)
            assert all(abs(card[k]-full[k]) < 1 for k in ("x", "width", "height")), (name, card, full)
            assert abs(full["y"]-card["y"]-144) < 1, (name, card, full)
            if name in ("hero-stat", "workflow-flow"):
                for selector_id in ("#ink", "#layer"):
                    assert page.locator(selector_id).bounding_box() == dict(x=0, y=144, width=1080, height=1440)
        for name,at in (("shape-morph",3.85),("archive-lighttable",3.65)):
            def frame():
                seek(at)
                from io import BytesIO
                from PIL import Image
                dom=page.evaluate("""()=>[...document.querySelectorAll('#root *')].filter(el=>!el.children.length && el.textContent.trim() && !['SCRIPT','STYLE'].includes(el.tagName)).map(el=>{
                    const r=el.getBoundingClientRect();
                    return [el.textContent,getComputedStyle(el).opacity,Math.round(r.x),Math.round(r.y)]
                })""")
                return dom,Image.open(BytesIO(page.screenshot())).convert("RGB")
            def check(sample,mode):
                from PIL import ImageChops, ImageStat
                assert sample[0]==reference[0],(name,mode,sample[0],reference[0])
                delta=ImageStat.Stat(ImageChops.difference(reference[1],sample[1]))
                assert max(delta.mean)<.1,(name,mode,delta.mean)
            render(name,example(name),"9x16","bauhaus")
            for i in range(int(at*30)):
                seek(i/30)
            reference=frame()
            seek(6.3)
            check(frame(),"reverse")
            render(name,example(name),"9x16","bauhaus")
            check(frame(),"direct")
        for key,selector in (("timeline",".tx"),("workflow-flow",".node"),("evidence-timeline",".ev-c"),
                             ("phrase-gloss",".gloss"),("compare-card",".name")):
            sample={**example(key),"_shot_seconds":9,"_object_events":[[6,"hide",1],[7,"recall",1],[8,"compare",2]]}
            render(key,sample)
            target=page.locator(selector).first
            seek(6.5)
            assert target.evaluate("e=>e.style.visibility")=="hidden",key
            seek(7.4)
            assert target.evaluate("e=>e.style.visibility")!="hidden",key
            seek(8.5)
            assert target.evaluate("e=>getComputedStyle(e).outlineStyle")=="solid",key
            seek(6.5)
            assert target.evaluate("e=>e.style.visibility")=="hidden",key
        render("phrase-gloss", {**example("phrase-gloss"), "_shot_seconds": 5,
                "_object_events": [[1.2, "focus", 1], [3.4, "hide", 1]]}, "16x9", "neo-brutal")
        phrase = page.locator(".original").first
        meaning = page.locator(".gloss").first
        seek(1.4)
        assert phrase.evaluate("e=>getComputedStyle(e).backgroundColor") == "rgb(255, 214, 10)"
        assert meaning.evaluate("e=>getComputedStyle(e).visibility") == "visible"
        seek(3.8)
        assert phrase.evaluate("e=>getComputedStyle(e).visibility") == "visible"
        assert meaning.evaluate("e=>getComputedStyle(e).visibility") == "hidden"
        seek(.9)
        assert not phrase.evaluate("e=>e.classList.contains('is-event-focus')")
        assert meaning.evaluate("e=>getComputedStyle(e).visibility") == "visible"
        render("glass-hero", example("glass-hero"), "9x16")
        seek(2)
        background = page.locator(".gh-bg").bounding_box()
        assert background["y"] <= 0 and background["y"] + background["height"] >= 1920
        render("lesson-board", {**example("lesson-board"), "_rail":True}, "9x16")
        assert page.locator(".lesson").bounding_box()["y"] < 240
        for name in ("chapter-bar", "color-wipe"):
            render(name, example(name), "9x16")
            assert page.locator("#layer").bounding_box() == dict(x=0, y=0, width=1080, height=1920)
        shots=engine.page_payloads(document(C,B,A),AL,[],(1920,1080))
        render("lesson-board",shots["P"])
        assert seek(1)=="1" and visible(".key")==[True,False,False]
        assert seek(3)=="2" and visible(".key")==[True,True,False]
        render("lesson-board",shots["R"])
        assert seek(0)=="2" and page.locator(".rail .panel").count()==0
        assert seek(3)=="1"
        render("lesson-board",shots["Q"])
        assert seek(0)=="1" and visible(".detail")==[True,False,False]
        assert seek(3)=="3" and visible(".detail")==[False,False,True]
        assert seek(.4)=="1" and not visible(".key")[2]
        for name,field,css in (("numbered-list","items",".item"),("boil-list","items",".bl-i")):
            rows=[{"text":x} if name=="numbered-list" else x for x in ("读","查","译")]
            doc=document({**A,"layout":name,"data":{"title":"示例",field:rows},"events":A["events"][:2]},
                         {**C,"layout":name})
            shots=engine.page_payloads(doc,AL,[],(1920,1080))
            render(name,shots["Q"])
            assert visible(css)==[True,True,False]
            seek(3)
            assert visible(css)==[True]*3
        for name,css in (("bo-checklist",".ci"),("bo-timeline",".tn"),("evidence-timeline",".ev-c")):
            rows = [{"time":str(i),"text":v,"source":"文稿"} for i,v in enumerate("读查写")]
            content = {"items":list("读查写")} if name=="bo-checklist" else {"events":rows}
            doc = document({**A,"layout":name,"data":content,"events":A["events"][:2]},
                           {**C,"layout":name})
            shots=engine.page_payloads(doc,AL,[],(1920,1080))
            for aspect in ("16x9","9x16"):
                render(name,shots["Q"],aspect)
                assert visible(css)==[True,True,False], (name,visible(css))
                seek(3)
                assert visible(css)==[True,True,True]
                seek(.4)
                assert visible(css)==[True,True,False]
        name="workflow-flow"
        data={"title":"流程","nodes":[{"label":v} for v in "读查写"]}
        doc=document({**A,"layout":name,"data":data,"events":A["events"][:2]},
                     {**C,"layout":name})
        shots=engine.page_payloads(doc,AL,[],(1920,1080))
        render(name,shots["Q"])
        assert visible(".node")==[True,True,False], visible(".node")
        seek(3.5)
        assert visible(".node")==[True]*3
        seek(.4)
        assert visible(".node")==[True,True,False]
        for name in ("lesson-board","transfer-board","evidence-focus"):
            data=json.loads((ROOT/"motion/templates"/name/"examples/demo.json").read_text())
            for aspect in ("16x9","9x16","3x4"):
                render(name,data,aspect)
                seek(.8)
                left=page.locator(".token").bounding_box() if name=="transfer-board" else None
                assert seek(2.7)=="2"
                if left:
                    assert page.locator(".token").bounding_box()!=left
                else:
                    assert visible(".detail")==[False,True,False]
                assert page.locator(".entry,.topic,.explain,.subject").evaluate_all(
                    "els=>els.every(n=>n.scrollHeight<=n.clientHeight+2 && n.scrollWidth<=n.clientWidth+2)")
                if os.environ.get("PAGE_SHOTS"):
                    page.screenshot(path=str(Path(os.environ["PAGE_SHOTS"])/f"{name}-{aspect}.png"))
        assert not errors,errors
        browser.close()


if __name__=="__main__":
    test_pages()
