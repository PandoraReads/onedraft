"""Seek actual templates in a local browser. No API calls."""
import json
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"),str(ROOT/"motion/tools")]
import track_motion as tm
from capture import find_chrome
from render_motion import build_page


def test_knowledge():
    catalog = json.loads((ROOT/"motion/catalog/layouts.json").read_text())
    intervals = {f"L{i+1}":{"start":4*i, "span_end":4*(i+1)} for i in range(20)}
    with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=find_chrome())
        try:
            page = browser.new_page(viewport={"width":1920,"height":1080})
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            for m in catalog["layouts"]:
                if "reveal" not in m["capabilities"]["events"]:
                    continue
                name=m["name"]
                values={v["id"]:tm.decoded(v.get("default")) for v in m["vars"]}
                points=tm.markers(name,values)
                assert points, name
                events=[{"at":f"L{i+1}","index":i+1,"action":"reveal"} for i in range(len(points))]
                sample={"layout":name,"from":"L1","to":events[-1]["at"],"events":events,"data":values,"id":"S1"}
                data=tm.payload(sample,intervals,[],(1920,1080))
                path,_,_=build_page(ROOT/"motion/templates"/name,ROOT/"motion/styles/handdrawn-notes.css",
                                    "16x9",data,Path(d)/name)
                path.write_text(path.read_text().replace("const native = window.__timelines", "const native = window.__native = window.__timelines"))
                page.goto(path.as_uri())
                assert not errors, (name,errors)
                if len(points) >= 2 and name not in tm.DIRECT:
                    for t,expected in [(3.85,False),(5.1,True),(3.85,False)]:
                        cur=page.evaluate("""t=>{window.__timelines.root.seek(t,false);return window.__native.time()}""",t)
                        assert (cur>=points[1])==expected,(name,t,cur,points)
        finally:
            browser.close()


if __name__=="__main__":
    test_knowledge()
