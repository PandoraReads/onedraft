import ast
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workbench"))
import ai  # noqa: E402
import model_routes as R  # noqa: E402


class ModelRoutes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.file = self.base / "config.json"
        self.enterContext(patch.multiple(ai, CONF_DIR=self.base, CONF=self.file, USAGE=self.base / "usage"))
        self.enterContext(patch.object(ai, "key_of", return_value=("mock", "mock")))
        self.enterContext(patch.object(ai, "resolve_cli", return_value=(False, "")))
        self.transport = self.enterContext(patch.object(ai, "_post", side_effect=AssertionError))
        self.cli = self.enterContext(patch.object(ai, "_chat_cli", side_effect=AssertionError))
        self.new = R.read({})

    def test_new(self):
        self.assertEqual(len(R.GROUPS), 7)
        self.assertFalse(any(ai.config()["tasks"].values()))
        self.assertFalse(self.file.exists())
        with self.assertRaises(ai.AIError):
            ai.chat("voice", [])
        with self.assertRaises(ai.AIError):
            ai.chat("unknown", [])
        with self.assertRaises(ai.AIError):
            ai.chat("director", [], provider="glm")

    def save(self, **changes):
        return ai.save_config({"routing": {**self.new, **changes}})

    def test_routes(self):
        sel = self.save(
            text="deepseek",
            vision="glm",
            groups={"plan": "glm", "motion": "glm"},
            tasks={"voice": "glm", "director_repair": "glm", "motion_check": "@default"},
        )
        for t in ["director_plan", "motion_html", "voice", "director_repair", "motion_check"]:
            self.assertEqual(sel["tasks"][t], "glm")
        for t in ["director", "captions_polish", "material_query", "own_parse"]:
            self.assertEqual(sel["tasks"][t], "deepseek")
        for t in ["deep", "director_review", "director_vision", "asset_pick"]:
            self.assertEqual(sel["tasks"][t], "")
        self.assertEqual(sel["tasks"], ai.config()["tasks"])
        self.assertNotIn("key", sel["providers"]["glm"])
        self.assertEqual(sel["routing"]["text"], "deepseek")

    def test_migration(self):
        original = {
            "tasks": {
                "voice": "glm",
                "director": "glm",
                "motion": "glm",
                "revise": "deepseek",
                "deep": "deepseek",
            }
        }
        self.file.write_text(json.dumps(original))
        sel = ai.public_config()
        self.assertEqual(json.loads(self.file.read_text()), original)
        self.assertTrue(sel["legacy"])
        for t in [
            "captions_polish",
            "director_plan",
            "motion_html",
            "own_parse",
            "material_batch",
            "director_partial",
        ]:
            self.assertEqual(sel["tasks"][t], "glm")
        for t in ["asset_pick", "fit_image", "motion_check", "revise", "material_query"]:
            self.assertEqual(sel["tasks"][t], "deepseek")
        saved = ai.save_config({"routing": sel["routing"]})
        self.assertEqual(saved["tasks"], sel["tasks"])
        self.assertFalse(saved["legacy"])
        self.assertEqual(json.loads(next(self.base.glob("*.bak")).read_text()), original)
        self.assertEqual(ai.save_config({"providers": {}})["tasks"], sel["tasks"])

    def test_validation(self):
        ai.save_config({"providers": {"local": {"kind": "cli", "vision": True}}})
        for changes in [
            dict(text="missing"),
            dict(vision="local"),
            dict(groups={"bad": "glm"}),
            dict(tasks={"wrong": "glm"}),
            dict(tasks={"director_vision": "local"}),
            dict(tasks={"motion": "@default"}),
            dict(tasks=[]),
            dict(text=1),
        ]:
            with self.assertRaises(ValueError):
                self.save(**changes)
        self.save(text="local")
        with self.assertRaises(ValueError):
            ai.save_config({"remove": ["local"]})
        with self.assertRaises(ai.AIError):
            ai.chat("voice", [{"content": [{"type": "image_url"}]}])
        self.cli.assert_not_called()
        with self.assertRaises(ai.AIError):
            ai.chat("deep", [], provider="glm")
        self.transport.assert_not_called()

    def test_review_and_override(self):
        self.save(text="deepseek", vision="glm", tasks={"director_vision": "@default"})
        with self.assertRaises(ai.AIError):
            ai.chat("director_vision", [])
        self.transport.side_effect = [io.BytesIO(b'data: {"choices":[{"delta":{"content":"OK"}}]}\n')] * 2
        self.assertEqual(ai.chat("project_agent", [], provider="glm"), "OK")
        self.assertEqual(ai.public_config()["recent"][0]["provider"], "glm")
        self.assertEqual(ai.config()["tasks"]["project_agent"], "deepseek")

    def test_usage(self):
        self.save(text="deepseek")
        self.transport.side_effect = [
            io.BytesIO(b'data: {"choices":[{"delta":{"content":"x"},"finish_reason":"length"}]}\n'),
            io.BytesIO(b'data: {"choices":[{"delta":{"content":"y"}}]}\n'),
            io.BytesIO(
                b'data: {"choices":[{"delta":{"content":"{}"}}],"usage":{"prompt_tokens":4,"completion_tokens":2}}\n'
            ),
        ]
        self.assertEqual(ai.chat_json("director", "system", "user"), {})
        sel = ai.public_config()
        self.assertEqual(sel["usage"]["director"]["calls"], 3)
        self.assertEqual(sel["usage"]["director"]["in"], 4)
        self.assertEqual([e["reason"] for e in sel["recent"]], ["格式重试", "截断续写", "正常"])
        self.assertEqual(len({e["operation"] for e in sel["recent"]}), 1)
        self.assertNotIn("system", ai.USAGE.read_text())

    def test_asset_pick(self):
        import track_engine as engine
        import pipeline as P
        import media

        clip = {"id": "x", "type": "video", "query": "dog", "_duration": 2, "_text": "小狗"}
        cfg = {"aspect": "9x16"}
        cache = {}
        self.save(text="deepseek", vision="glm", tasks={"asset_pick": "@default"})
        with (
            patch.object(P, "W", return_value=self.base),
            patch.object(media, "public_config", return_value={"ready": True, "ai_pick": True}),
            patch.object(media, "config", return_value={"ai_pick": True}),
            patch.object(media, "search", return_value=[{"dur": 1}, {"dur": 3}, {"dur": 4}]),
            patch.object(media, "ai_pick", return_value=({"dur": 4}, "ok")) as picker,
            patch.object(media, "fetch", side_effect=lambda c: str(c["dur"])),
        ):
            self.assertEqual(str(engine._media(P, "p", cfg, clip, cache)), "3")
            picker.assert_not_called()
            enabled = {**cfg, "track_ai_pick": True}
            self.assertEqual(str(engine._media(P, "p", enabled, clip, cache)), "4")
            self.assertEqual(picker.call_args.args[0], "小狗")
            self.assertEqual(str(engine._media(P, "p", enabled, clip, cache)), "4")
            picker.assert_called_once()
            self.save(text="deepseek")
            self.assertEqual(str(engine._media(P, "p", enabled, clip, cache)), "3")
            picker.assert_called_once()

    def test_optional(self):
        import pipeline as P

        self.assertIsNone(P._motion_check(self.base / "bad.mp4")[0])
        self.save(text="deepseek", vision="glm", tasks={"motion_check": "@default"})
        with patch.object(P, "media_dur", side_effect=ValueError):
            self.assertIsNone(P._motion_check(self.base / "bad.mp4")[0])
        with self.assertRaises(ai.AIError):
            ai.chat("motion_check", [])
        self.transport.assert_not_called()

    def test_preview(self):
        result = ai.preview({**self.new, "text": "glm", "tasks": {"asset_pick": "@default"}})
        self.assertEqual(result["director"]["provider"], "glm")
        self.assertEqual(result["asset_pick"]["issue"], "未指定模型")
        self.assertFalse(self.file.exists())
        ai.save_config({"providers": {"test": {"kind": "cli", "model": "optional"}}})
        result = ai.preview({**self.new, "text": "test"})
        self.assertEqual(result["director"]["issue"], "未检测到命令")
        self.assertFalse(ai.config()["tasks"]["director"])

    def test_blocked(self):
        self.save(text="glm")
        self.transport.side_effect = ai.AIError("quota")
        with self.assertRaises(ai.AIError):
            ai.chat_json("voice", "a", "b")
        self.transport.assert_called_once()
        self.assertEqual(ai.usage_summary()["voice"]["failed"], 1)
        with patch.object(ai, "key_of", return_value=("", "")):
            with self.assertRaises(ai.AIError):
                ai.chat("voice", [])
        self.transport.assert_called_once()
        self.assertTrue(ai.public_config()["recent"][0]["skipped"])

    def test_usage_scope(self):
        with ai.usage_log.operation("work", target="video1"):
            with ai.usage_log.request("test", "默认文本"):
                ai.usage_log.log(ai.USAGE, "director_repair", "model", {}, 2, True)
        self.assertEqual(ai.usage_log.history(ai.USAGE, {"video1"})[1][0]["reason"], "导演稿返修")
        self.assertEqual(ai.usage_log.history(ai.USAGE, {"video2"})[1], [])

    def test_real_caption_batches(self):
        import pipeline as P
        from contextlib import ExitStack

        caps = [{"text": str(i)} for i in range(120)]
        (self.base / "captions.json").write_text(json.dumps({"captions": caps}))
        self.save(text="deepseek", tasks={"caption_translate": "glm"})
        self.transport.side_effect = [
            io.BytesIO(b'data: {"choices":[{"delta":{"content":"{}"}}]}\n') for _ in range(5)
        ]
        with ExitStack() as stack:
            for k, v in (("load", {}), ("W", self.base), ("_script", {}), ("_bilingual_glossary", [])):
                stack.enter_context(patch.object(P, k, return_value=v))
            with ai.usage_log.operation(target="pid"):
                P.captions_polish("pid")
                P._translate_caption_pairs("pid", {}, "en", list(enumerate(["a"] * 120)))
        recent = ai.public_config()["recent"]
        self.assertEqual([r["batch"] for r in recent], [3, 2, 1, 2, 1])
        self.assertEqual([r["provider"] for r in recent], ["glm"] * 3 + ["deepseek"] * 2)

    def test_no_silent_planner_fallback(self):
        import writer
        import pipeline as P

        with (
            patch.object(
                P, "_motion_decision_lib", return_value={"intents": [{"id": "a", "name": "a", "signal": "a"}]}
            ),
            patch.object(writer.ai, "chat_json", side_effect=ai.AIError("quota")),
        ):
            with self.assertRaises(ai.AIError):
                writer.plan_layouts_for_director([{"id": "L1", "text": "说明"}])

    def test_saved_model_validation(self):
        for template in ({"name": 1}, {"vision": "false"}, {"max_tokens": 0}, None):
            with self.assertRaises(ValueError):
                ai.save_config({"providers": {"local": template}})
        for body in (
            {"providers": []},
            {"remove": [1]},
            {"tasks": {"voice": "unknown"}},
            {"tasks": {"unknown": "glm"}},
        ):
            with self.assertRaises(ValueError):
                ai.save_config(body)
        self.assertFalse(self.file.exists())
        ai.save_config({"providers": {"my_cli": {"kind": "cli", "key": "mock"}}})
        ai.save_config({"providers": {"my_cli": {"key": "-"}}})
        self.assertNotIn("key", ai.config()["providers"]["my_cli"])
        with self.assertRaises(ValueError):
            ai.save_config({"tasks": {"voice": "glm"}})
        self.assertNotIn("my_cli", ai.save_config({"remove": ["my_cli"]})["providers"])

    def test_registered(self):
        for file in (ROOT / "workbench").glob("*.py"):
            src = ast.parse(file.read_text())
            for call in (c for c in ast.walk(src) if isinstance(c, ast.Call)):
                if ast.unparse(call.func) in ("ai.chat", "ai.chat_json", "ai.chat_json_msgs") and isinstance(
                    call.args[0], ast.Constant
                ):
                    self.assertIn(call.args[0].value, R.TASKS, file.name)


if __name__ == "__main__":
    unittest.main()
