"""Public gallery previews and template archives shipped with a release."""
import json
from pathlib import Path
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs/motion"


class MotionSiteTests(unittest.TestCase):
    def test_gallery_matches_app(self):
        app = json.loads((ROOT / "motion/catalog/layouts.json").read_text(encoding="utf-8"))
        site = json.loads((SITE / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(site["count"], len(app["layouts"]))
        self.assertEqual(site["style_packs"], app["styles"])
        names = {layout["name"] for layout in app["layouts"]}
        self.assertEqual({item["name"] for item in site["layouts"]}, names)
        self.assertEqual({file.stem for file in (SITE / "packs").glob("*.zip")}, names)
        for theme in app["styles"]:
            self.assertTrue((SITE / "assets/styles" / (theme["name"] + ".css")).is_file())

    def test_archives_and_previews_are_complete(self):
        for archive in (SITE / "packs").glob("*.zip"):
            name = archive.stem
            with self.subTest(name=name), zipfile.ZipFile(archive) as pack:
                self.assertEqual(len(pack.namelist()), len(set(pack.namelist())))
                self.assertEqual(json.loads(pack.read(f"{name}/meta.json"))["id"], name)
                self.assertNotIn(b"<!--OD_BOARD-->", pack.read(f"{name}/template.html"))
                page = (SITE / "t" / name / "index.html").read_text(encoding="utf-8")
                self.assertNotRegex(page, r"__SHOT_DURATION__|<!--OD_BOARD-->|__DUR__|__W__|__H__")


if __name__ == "__main__":
    unittest.main()
