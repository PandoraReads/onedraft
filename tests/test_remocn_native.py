"""Exercise every bundled Remocn layout through the offline native entry point."""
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


class RemocnNativeTest(unittest.TestCase):
    def test_every_layout_changes_and_seeks_deterministically(self):
        entries = json.loads((ROOT / "motion/third-party/remocn-native/scenes.json").read_text())
        layouts = {row["name"] for row in json.loads((ROOT / "motion/catalog/layouts.json").read_text())["layouts"]}
        self.assertTrue({entry["id"] for entry in entries} <= layouts)
        with tempfile.TemporaryDirectory() as work, sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=find_chrome())
            page = browser.new_page(offline=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for index, entry in enumerate(entries):
                with self.subTest(layout=entry["id"]):
                    directory = ROOT / "motion/templates" / entry["id"]
                    for aspect in ("16x9", "9x16"):
                        file, length, _ = build_page(directory, ROOT / "motion/styles/bauhaus.css",
                                                    aspect, {}, work)
                        page.goto(file.as_uri() + f"?scene={index}-{aspect}")
                        error = page.evaluate("""seconds => {
                            const host = document.querySelector('#remocn-host');
                            if (host.dataset.error) return host.dataset.error;
                            const timeline = window.__timelines.root;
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

                            const frame = part => {
                                timeline.seek(seconds * part, false);
                                return signature(host);
                            };
                            const widget = Boolean(host.dataset.mode);
                            const a = frame(widget ? .09 : .2), b = frame(widget ? .34 : .65);
                            const c = frame(widget ? .66 : .89), d = frame(widget ? .09 : .2);
                            if (!c || /=["'][^"']*(?:NaN|Infinity)/.test(a + b + c)) return '缺少画面或无效的坐标';
                            if (a === b && b === c) return '画面没有变化';
                            if (a !== d) return '回跳到同一帧的画面不一致';
                            return '';
                        }""", length)
                        self.assertFalse(error, error)
                        self.assertFalse(errors, errors)
            browser.close()


if __name__ == "__main__":
    unittest.main()
