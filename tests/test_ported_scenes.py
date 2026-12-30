"""Exercise the native timed output and editable input of the newly ported scene library."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "motion/tools"))
from capture import find_chrome
from render_motion import build_page


class PortedSceneTest(unittest.TestCase):
    def test_default_frames_are_repeatable(self):
        scenes = json.loads((ROOT / "motion/third-party/ported-scenes/scenes.json").read_text())
        supported = {entry["name"] for entry in json.loads((ROOT / "motion/catalog/layouts.json").read_text())["layouts"]}
        self.assertTrue({scene["id"] for scene in scenes} <= supported)
        with tempfile.TemporaryDirectory() as work, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            page = browser.new_page(offline=True)
            for index, scene in enumerate(row for row in scenes if row["sourceRepo"] != "shader"):
                with self.subTest(scene=scene["id"]):
                    self.check_scene(page, work, scene, "16x9", {}, index)
                    self.check_scene(page, work, scene, "9x16", {}, index)

    def check_scene(self, page, work, scene, aspect, data, index):
        output, seconds, _ = build_page(ROOT / "motion/templates" / scene["id"],
                                       ROOT / "motion/styles/bauhaus.css", aspect, data, work)
        page.goto(output.as_uri() + f"?scene={index}-{aspect}")
        reason = page.evaluate("""seconds => {
           const target = document.querySelector('#remocn-host');
           if (target.dataset.error) return target.dataset.error;
           const timeline = window.__timelines?.root;
           if (!timeline) return "没有时间线";
function signature(host) {
  return JSON.stringify(Array.from(host.querySelectorAll('*'), node => {
    const attributes = Array.from(node.attributes, attr => [attr.name,attr.value])
      .filter(pair=>pair[0]!=='style').sort();
    const style = Array.from(node.style??[], key =>
      [key,node.style.getPropertyValue(key),node.style.getPropertyPriority(key)]).sort();
    const text = [...node.childNodes].filter(child=>child.nodeType===3).map(child=>child.textContent);
    return [node.tagName,attributes,style,text,node.childElementCount];
  }));
}

           const frame = t => {timeline.seek(t * seconds, false); return signature(target)};
           const a = frame(.1), b = frame(.39), c = frame(.76);
           if (!b || a === b && b === c) return "没有可见变化";
           if (b !== frame(.39)) return "回跳不一致";
           return "";
        }""", seconds)
        self.assertFalse(reason, reason)

    def test_editing_visible_labels(self):
        demos = {
            "effects-chord-diagram": {"title": "关系流向"},
            "shots-metric-recap": {"title": "读书记录"},
            "shotcraft-autolayout-gap-dial": {"shotCaption": "自定义间距"},
        }
        with tempfile.TemporaryDirectory() as work, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            page = browser.new_page(offline=True)
            for entry,props in demos.items():
                file, duration, _ = build_page(ROOT / "motion/templates" / entry,
                                              ROOT / "motion/styles/bauhaus.css", "16x9", {"props":props}, work)
                page.goto(file.as_uri())
                page.evaluate("t => { window.__timelines.root.seek(t * .73, false) }", duration)
                self.assertIn(next(iter(props.values())), page.locator("#remocn-host").text_content())


if __name__ == "__main__":
    unittest.main()
