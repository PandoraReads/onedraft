"""Exercise every registered Viz Gallery composition with the native renderer."""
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


class VizGalleryTest(unittest.TestCase):
    def test_each_variant_renders_offline(self):
        items = json.loads((ROOT / "motion/third-party/viz-gallery/variants.json").read_text())
        catalog = json.loads((ROOT / "motion/catalog/layouts.json").read_text())
        layouts = {entry["name"] for entry in catalog["layouts"]}
        self.assertEqual(len(items), 86)
        self.assertTrue({item["id"] for item in items} <= layouts)
        with tempfile.TemporaryDirectory() as work, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            page = browser.new_page(offline=True)
            violations = []
            page.on("pageerror", lambda error: violations.append(str(error)))
            for index, item in enumerate(items):
                name = item["id"]
                with self.subTest(layout=name):
                    directory = ROOT / "motion/templates" / name
                    file, duration, _ = build_page(
                        directory, ROOT / "motion/styles/bauhaus.css", "16x9", {}, work
                    )
                    page.goto(file.as_uri() + "?variant=" + str(index))
                    self.assertTrue(page.evaluate("Boolean(window.__timelines?.root)"), violations)
                    self.assertFalse(violations)
                    self.assertTrue(page.evaluate("""duration => {
                      const target = document.querySelector('#viz-host');
                      const timeline = window.__timelines.root;
                      if (target.dataset.error || !target.querySelector('[data-node]')) return false;
                      timeline.seek(duration * .44, false);
                      const middle = target.innerHTML;
                      timeline.seek(duration * .99, false);
                      const end = target.innerHTML;
                      timeline.seek(duration * .44, false);
                      return middle !== end && middle === target.innerHTML;
                    }""", duration))
            browser.close()

    def test_edited_source_and_invalid_type(self):
        directory = ROOT / "motion/templates/effects-viz-gallery--bar"
        with tempfile.TemporaryDirectory() as work, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            page = browser.new_page(offline=True)
            for source, expected in [
                ('viz bar "阅读统计" { item "小说" 14\n item "访谈" 8 }', "阅读统计"),
                ('viz area "不允许的类型" { item "A" 4 }', "图解数据有误"),
                ('viz bar "Extra" { item "A" 4 } node "Unexpected" {}', "图解数据有误"),
            ]:
                file, _, _ = build_page(directory, ROOT / "motion/styles/bauhaus.css", "9x16",
                                        {"source": source}, work)
                page.goto(file.as_uri())
                self.assertTrue(page.evaluate("Boolean(window.__timelines?.root)"))
                self.assertIn(expected, page.locator("#viz-host").text_content())
            browser.close()


if __name__ == "__main__":
    unittest.main()
