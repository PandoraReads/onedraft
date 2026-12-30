"""Check catalog registration and offline frame seeking for the Effects batch."""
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

LAYOUTS = ("effects-donut-progress", "effects-sunburst-rings", "effects-sankey-flow")


class NativeEffectsTest(unittest.TestCase):
    def test_offline_catalog_and_seek(self):
        catalog = json.loads((ROOT / "motion/catalog/layouts.json").read_text())
        registered = {layout["name"] for layout in catalog["layouts"]}
        self.assertTrue(set(LAYOUTS) <= registered)
        with tempfile.TemporaryDirectory() as folder, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            page = browser.new_page(offline=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for layout in LAYOUTS:
                directory = ROOT / "motion/templates" / layout
                for config in ({}, json.loads((directory / "examples/custom.json").read_text())):
                    for aspect in ("16x9", "9x16"):
                        with self.subTest(layout=layout, aspect=aspect, custom=bool(config)):
                            file, seconds, _ = build_page(
                                directory, ROOT / "motion/styles/bauhaus.css", aspect, config, folder
                            )
                            page.goto(file.as_uri())
                            self.assertFalse(errors, errors)
                            self.assertTrue(page.evaluate("""seconds => {
                                const stage = document.querySelector("canvas");
                                const timeline = window.__timelines.root;
                                timeline.seek(0, false);
                                const first = stage.toDataURL();
                                timeline.seek(seconds * .92, false);
                                const last = stage.toDataURL();
                                timeline.seek(seconds * .32, false);
                                timeline.seek(seconds * .92, false);
                                return first !== last && stage.toDataURL() === last;
                            }""", seconds))
            browser.close()


if __name__ == "__main__":
    unittest.main()
