"""Render the actual GSAP pages and inspect their state before and after each narration cue."""
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "workbench"), str(ROOT / "motion/tools")]
from capture import find_chrome
from render_motion import build_page
from shot_plan import layout_runs, shot_data


def payload(name, focus):
    entries = ["原句", "搭配", "复述"]
    key = "blocks" if name == "brick-stack" else "items"
    values = [{"text": value} for value in entries] if name == "numbered-list" else entries
    lines = [{"id": f"L{i+1}", "visual": {"type": "layout", "layout": name,
              "data": {"title": "怎么学", key: values if focus else values[:i+1],
                       **({"highlight": i+1} if focus else {})}}} for i in range(3)]
    aligned = {l["id"]: {"start": i*4, "span_end": i*4+4} for i, l in enumerate(lines)}
    runs = layout_runs({"lines": lines, "edit_design": {"hold_layouts": True}}, aligned)
    assert runs == {"L1": ("L1", "L2", "L3")}
    return shot_data(runs["L1"], {l["id"]: l for l in lines}, aligned)


def test_beats():
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as folder:
        browser = pw.chromium.launch(executable_path=find_chrome())
        try:
            page = browser.new_page()
            def render(name, focus=False):
                path, _, _ = build_page(ROOT / "motion/templates" / name, ROOT / "motion/styles/handdrawn-notes.css",
                                        "16x9", payload(name, focus), Path(folder) / (name + str(focus)))
                page.goto(path.as_uri())
                page.evaluate("document.fonts.ready")
            def visible(selector, when):
                return page.evaluate("""([s,t]) => {
                    window.__timelines.root.seek(t, false);
                    return [...document.querySelectorAll(s)].map(el=>Number(getComputedStyle(el).opacity) > 0.9);
                }""", [selector, when])
            for name, css in (("numbered-list", ".item"), ("boil-list", ".bl-i"), ("brick-stack", ".bk-l")):
                render(name)
                assert visible(css, 3.9) == [True, False, False], name
                assert visible(css, 7.9) == [True, True, False], name
                assert visible(css, 10) == [True, True, True], name
            render("numbered-list", True)
            assert visible(".shot-focus", 3.9) == [True, False, False]
            assert visible(".shot-focus", 7.9) == [False, True, False]
            assert visible(".shot-focus", 10) == [False, False, True]
        finally:
            browser.close()


if __name__ == "__main__":
    test_beats()
