"""Verify removed effects stay out of active choices and old projects still validate."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RETAINED = {"manga-moment", "shape-morph", "stained-window", "vhs-tape"}
REMOVED = {
    "dither-print", "double-exposure", "scale-zoom", "scratch-film",
    "microscope-zoom", "pop-wall", "riso-layers", "woodcut-carve", "pen-wash",
    "stick-teacher", "impasto-strokes", "origami-fold", "shadow-play",
    "portal-worlds", "map-explainer", "satellite-briefing", "precise-mechanism",
    "thermal-camera", "frame-break",
    "sticker-swap", "telestrator", "data-blocks", "data-stripes",
    "one-line", "funnel", "museum-exhibit",
}


class RetiredLayoutTest(unittest.TestCase):
    def test_catalog_visibility_and_template_availability(self):
        catalog = json.loads((ROOT / "motion/catalog/layouts.json").read_text())
        published = {row["name"] for row in catalog["layouts"]}
        excluded = set(json.loads((ROOT / "motion/catalog/retired_imports.json").read_text()))
        self.assertTrue((RETAINED | REMOVED) <= excluded)
        self.assertFalse(excluded & published)
        self.assertFalse(excluded & {name.removeprefix("remocn-") for name in published})
        self.assertEqual({row["name"] for row in catalog["legacy_layouts"]}, RETAINED)
        for name in RETAINED:
            self.assertTrue((ROOT / "motion/templates" / name / "template.html").is_file(), name)
        for name in REMOVED:
            self.assertFalse((ROOT / "motion/templates" / name).exists(), name)
        usage = json.loads((ROOT / "motion/catalog/layout_usage.json").read_text())
        for row in usage["intents"] + usage["scenarios"]:
            self.assertFalse((REMOVED | RETAINED) & set(row.get("picks", ())))
        self.assertFalse((REMOVED | RETAINED) & usage["layouts"].keys())


if __name__ == "__main__":
    unittest.main()
