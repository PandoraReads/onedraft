"""Offline regression tests for shot planning, reuse, validation and rendering."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "workbench"), str(ROOT / "motion/tools")]
import pipeline
import writer
import check_script


def line(n, **changes):
    return {"id": f"L{n}", "text": "再看这个数字", "chapter": 1,
            "visual": {"type": "layout", "layout": "hero-stat", "data": {"value": "15"}},
            **changes}


def script(*lines):
    return {"lines": list(lines), "edit_design": {"hold_layouts": True}}


def library():
    intent = {"id": "number", "name": "数字", "picks": ["a", "b"]}
    info = {"intents": ["number"], "label": "数字", "tone": "纸感", "slot": "main", "intent_names": ["数字"], "when": ""}
    return {"intents": [intent], "by_intent": {"number": intent}, "iname": {"number": "数字"},
            "by_layout": {"a": info, "b": info, "c": {**info, "intents": ["list"]}}}


class Director(unittest.TestCase):
    def test_authoritative_rules(self):
        for path in ["workbench/prompts/director.md", "workbench/prompts/editing.md",
                     "motion/catalog/layout_guide.md", "motion/tools/layout_catalog.py"]:
            rules = (ROOT / path).read_text()
            self.assertIn("不设最低版式数", rules)
            self.assertNotRegex(rules, r"至少用? ?6 种|35%|同一[个]?版式全片最多|尽量别重复用")
        self.assertNotIn("连用 3 句以上", (ROOT / "motion/tools/check_script.py").read_text())

    def test_checker_allows_reuse_and_speech(self):
        for count in (25, 75, 210):
            for visual in (line(1)["visual"], {"type": "aroll"}):
                warnings = []
                check_script.variety(script(*(line(i, visual=visual) for i in range(8))), count, warnings)
                self.assertFalse(warnings)

    def test_style_drift_and_overload(self):
        warnings = []
        other = {**line(1)["visual"], "style": "different"}
        check_script.variety({"style_pack": "paper", "lines": [
            line(1), line(2, visual=other, sticker="x", kw_fx={"数字": {}}, aroll_fx="x"), line(3)
        ]}, 60, warnings)
        self.assertIn("风格", str(warnings))
        self.assertIn("叠", str(warnings))

    def test_rank(self):
        rank = pipeline._rank_motion_candidates
        self.assertEqual(rank(library(), "number", preferred=["b", "c"])[0]["name"], "b")
        self.assertEqual(rank(library(), "number", preferred=["b"], avoid=["b"])[0]["name"], "a")
        self.assertEqual(len(rank(library(), "number", preferred=["c"])), 2)

    def test_plan(self):
        items = [{"id": f"L{i}", "intent": "number", "shot": "L1", "suit": "layout"} for i in range(1, 6)]
        with patch.object(writer.ai, "chat_json", return_value={"items": items}) as call, \
                patch.object(pipeline, "_motion_decision_lib", return_value=library()), \
                patch.object(writer, "_layout_dur_map", return_value={"a": 1, "b": 2.7}):
            text, selected = writer.plan_layouts_for_director(
                [line(1), line(2), line(3, screen_need="录屏 A"), line(4), line(5, chapter=2)],
                already_used=["b"], return_picked=True)
            call.assert_called_once()
            self.assertIn("L1、L2", text)
            self.assertIn("3.0s", text)
            self.assertIn("b(", text.splitlines()[0].split("→")[1].split("/")[0])
            self.assertIn("screen", text)
            self.assertNotIn("L4、L5", text)
            self.assertEqual(selected, {"a", "b"})

    def test_groups_and_boundaries(self):
        runs = pipeline.layout_runs
        self.assertEqual(runs(script(line(1), line(2), line(3))), {"L1": ("L1", "L2", "L3")})
        self.assertFalse(runs({"lines": [line(1), line(2)]}))
        for change in ({"transition": "a"}, {"chapter": 2}, {"screen_need": "A"},
                       {"visual": {**line(1)["visual"], "data": {"value": "25"}}},
                       {"visual": {"type": "aroll"}}):
            self.assertFalse(runs(script(line(1), line(2, **change))))
        for field in ({"key_line": "L1"}, {"plain_lines": ["L2"]}):
            self.assertFalse(runs({**script(line(1), line(2)), "edit_design": {"hold_layouts": True, **field}}))
        self.assertFalse(runs(script(line(1), line(2)), {"L1": {"start": 0, "span_end": 1}}))

    def test_budget(self):
        import render_motion
        with patch.object(render_motion, "duration_for", return_value=3.5):
            for sc, expected in [(script(line(1), line(2)), False),
                                 (script(line(1), line(2, visual={"type": "broll"})), True),
                                 (script(line(1), line(2, chapter=2)), True)]:
                warnings = []
                check_script.fit_check(sc, warnings)
                self.assertEqual(any("截" in w for w in warnings), expected)

    def test_progressive(self):
        def step(n, key, name):
            data = {"title": "三步", key: ["找原句", "看语境", "再复述"][:n]}
            return line(n, visual={"type": "layout", "layout": name, "data": data})
        for key, name in (("items", "numbered-list"), ("items", "boil-list"), ("blocks", "brick-stack")):
            lines = [step(n, key, name) for n in (1, 2, 3)]
            sc = script(*lines)
            al = {l["id"]: {"start": 1 + 2*i, "span_end": 3 + 2*i} for i, l in enumerate(lines)}
            ids = pipeline.layout_runs(sc, al)["L1"]
            self.assertEqual(ids, ("L1", "L2", "L3"))
            data = pipeline.shot_data(ids, {l["id"]: l for l in lines}, al)
            self.assertEqual(data[key], lines[-1]["visual"]["data"][key])
            self.assertEqual(data["_item_times"][1:], [2, 4])
            self.assertEqual(data["_shot_seconds"], 6)
            self.assertFalse(pipeline.layout_runs(script(lines[2], lines[0])))
            self.assertEqual(len(lines[0]["visual"]["data"][key]), 1)

    def test_timeline(self):
        sc = script(line(1), line(2), line(3, visual={"type": "aroll"}))
        p = {"script": "script.json", "title": "test", "aspect": "16x9", "aroll": "raw.mp4"}
        al = [{"id": f"L{i+1}", "start": 2*i, "end": 2*i+1.9, "span_end": 2*i+2} for i in range(3)]
        with tempfile.TemporaryDirectory() as tmp, patch.object(pipeline, "PROJECTS", Path(tmp)), \
                patch.object(pipeline, "load", return_value=p), patch.object(pipeline, "_log"), \
                patch.object(pipeline, "render_layout") as render, patch.object(pipeline, "media_dur", return_value=6), \
                patch.object(pipeline, "apply_packaging"), patch.object(pipeline, "edit_report", return_value=[]):
            work = Path(tmp) / "test/work"
            work.mkdir(parents=True)
            (work.parent / "script.json").write_text(json.dumps(sc))
            (work / "align.json").write_text(json.dumps(al))
            (work / "roughcut.json").write_text(json.dumps({"cuts": [{"src_start": 0, "src_end": 6}]}))
            pipeline.stage_layouts("test", {})
            render.assert_called_once()
            self.assertEqual(render.call_args.args[3]["_shot_seconds"], 4)
            render.call_args.args[4].touch()
            pipeline.stage_timeline("test", {})
            overlays = json.loads((work / "timeline.json").read_text())["overlays"]
            self.assertEqual(len(overlays), 1)
            self.assertEqual((overlays[0]["start"], overlays[0]["end"]), (0, 4))


    def test_chapters_after_voice_merge(self):
        voice = {"chapters": ["第一章", "第二章"], "lines": [
            line(1), line(2), line(3, chapter=2), line(4, chapter=2)]}
        sc = writer._merge_voice(script(*[line(i, text="改坏了") for i in range(1, 5)]), voice, "test", {})
        self.assertEqual(sc["lines"][1]["text"], "再看这个数字")
        self.assertNotIn("chapter", sc["lines"][1])
        self.assertEqual(pipeline.layout_runs(sc), {"L1": ("L1", "L2"), "L3": ("L3", "L4")})
        with patch.object(writer.ai, "chat_json", return_value={"items": [
                {"id": row["id"], "intent": "number", "suit": "layout", "shot": "L1"} for row in sc["lines"]]}), \
                patch.object(pipeline, "_motion_decision_lib", return_value=library()), \
                patch.object(writer, "_layout_dur_map", return_value={}):
            plan = writer.plan_layouts_for_director(sc["lines"])
            self.assertIn("L1、L2", plan)
            self.assertNotIn("L2、L3", plan)

    def test_regen_preserves_neighbors(self):
        original = script(line(1), line(2), line(3))
        with tempfile.TemporaryDirectory() as d, patch.object(writer, "cdir", return_value=Path(d)), \
                patch.object(writer, "run_check", return_value=("", [], [])), \
                patch.object(writer, "sync_projects"), patch.object(writer, "broll_rule", return_value=""), \
                patch.object(writer.D, "get_picks", return_value=[]), \
                patch.object(writer.ai, "chat_json", side_effect=[{"items": []}, {"lines": [
                    line(1, visual={"type": "aroll"}), line(2, visual={"type": "aroll"})]}]) as chat:
            path = Path(d) / "script.json"
            path.write_text(json.dumps(original))
            writer.regen_lines({}, "test", ["L2"])
            self.assertIn("相邻镜头", chat.call_args.args[2])
            rows = json.loads(path.read_text())["lines"]
            self.assertEqual(rows[0], original["lines"][0])
            self.assertEqual(rows[1]["visual"], {"type": "aroll"})


    def test_examples(self):
        for mode in ("talking", "tts", "screencast"):
            sample = json.loads(writer.sample_text(mode))
            doc = dict(sample, mode="own", aspect="16x9", topic="阅读", id="demo",
                       title_options=["示例"], opening="示例", chapters=["阅读"])
            with tempfile.TemporaryDirectory() as work:
                path = Path(work) / "example.json"
                path.write_text(json.dumps(doc))
                proc = subprocess.run([sys.executable, str(ROOT / "motion/tools/check_script.py"), str(path)],
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertNotIn("提醒", proc.stdout)

    def test_presentation(self):
        sc = writer._presentation({"style_pack": "other", "edit_design": {"key_line": "L1"}}, "paper", "pk")
        self.assertEqual(sc["style_pack"], "paper")
        self.assertFalse(sc["style_rotate"])
        self.assertTrue(sc["edit_design"]["hold_layouts"])
        self.assertEqual(sc["edit_design"]["key_line"], "L1")
        self.assertEqual(sc["packaging_preset"], "pk")


if __name__ == "__main__":
    unittest.main()
