"""Exercise the visible WebGL output through the native playback and capture clock."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "motion/tools"))
from capture import find_chrome
from render_motion import build_page


class ShaderSceneTest(unittest.TestCase):
    def test_all_shaders_draw_and_reseek(self):
        scenes = json.loads((ROOT / "motion/third-party/ported-scenes/scenes.json").read_text())
        shaders = [item for item in scenes if item["sourceRepo"] == "shader"]
        self.assertTrue(shaders)
        with tempfile.TemporaryDirectory() as work, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            for index, item in enumerate(shaders):
                # Check every shader, with portrait coverage distributed across the same set.
                width, height = (180, 320) if index % 2 else (320, 180)
                with self.subTest(layout=item["id"], width=width):
                    file, seconds, _ = build_page(
                        ROOT / "motion/templates" / item["id"], ROOT / "motion/styles/bauhaus.css",
                        "data", {"canvas": [width,height], "props": item["props"]}, work
                    )
                    page = browser.new_page(offline=True, viewport={"width": width, "height": height})
                    page.goto(file.as_uri())
                    self.assertEqual(page.locator("[data-error]").count(), 0)
                    page.wait_for_selector("#remocn-host canvas", timeout=3500)

                    def frame(fraction):
                        page.evaluate("""async t => {
                            window.__timelines.root.seek(t,false);
                            await window.ODSeek(t);
                        }""", fraction * seconds)
                        return Image.open(io.BytesIO(page.screenshot())).convert("RGB")

                    first, later, repeated = frame(.20), frame(.68), frame(.20)
                    self.assertGreater(max(ImageStat.Stat(ImageChops.difference(first,later)).mean), .4)
                    self.assertLessEqual(max(ImageStat.Stat(ImageChops.difference(first,repeated)).mean), .32)
                    page.close()
            browser.close()


if __name__ == "__main__":
    unittest.main()
