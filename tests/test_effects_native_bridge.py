"""Verify original Effects components through OneDraft's GSAP entry point."""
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


class EffectsBridgeTest(unittest.TestCase):
    def test_default_and_editable_frames(self):
        specs = json.loads((ROOT / "motion/third-party/effects-native/scenes.json").read_text())
        with tempfile.TemporaryDirectory() as work, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            page = browser.new_page(offline=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for name, spec in specs.items():
                with self.subTest(component=name):
                    directory = ROOT / "motion/templates" / name
                    title_field = next((key for key in ("title", "label", "text", "quote", "stat", "finalWord")
                                        if key in spec["props"]), None)
                    title = "替换文字"
                    for aspect, props in (("16x9", {}), ("9x16", {title_field: title} if title_field else {})):
                        file, duration, _ = build_page(directory, ROOT / "motion/styles/bauhaus.css",
                                                       aspect, {"props": props}, work)
                        page.goto(file.as_uri())
                        host = page.locator('#effects-host')
                        self.assertIsNone(host.get_attribute('data-error'))
                        self.assertTrue(page.evaluate("""seconds => {
                            const timeline = window.__timelines.root;
                            const host = document.querySelector('#effects-host');
                            timeline.seek(seconds * .15, false);
                            const early = host.innerHTML;
                            timeline.seek(seconds * .92, false);
                            const late = host.innerHTML;
                            timeline.seek(seconds * .15, false);
                            return early !== late && early === host.innerHTML &&
                              !/NaN|Infinity/.test(late);
                        }""", duration))
                        self.assertFalse(errors)
            browser.close()


if __name__ == "__main__":
    unittest.main()
