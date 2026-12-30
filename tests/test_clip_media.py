"""Offline integration of the clip inspector, project revisions and provider adapters."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / part) for part in ("workbench", "engine", "motion/tools")]
import pipeline as P
import track_engine as tracks
import clip_media as clips
import media
import ai_image
import ai_video

PIC = {"id": "pexafy_01", "url": "https://images.example.invalid/b.jpg", "thumb": "https://images.example.invalid/thumb.jpg",
       "site": "Pexafy", "author": "photo", "source": "example"}
VIDEO = {**PIC, "site": "Pixabay", "id": "pixabay_33", "dur": 12, "url": "https://example.invalid/sample.mp4"}


class ClipMedia(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.enterContext(patch.object(P, "PROJECTS", Path(temp.name)))
        self.enterContext(patch.object(media, "config", return_value={"ai_video": {"duration": 5}}))
        self.project = P.PROJECTS / "local"
        self.raw = self.project / "raw"
        self.raw.mkdir(parents=True)
        (self.project / "work").mkdir()
        self.original = self.raw / "original.png"
        Image.new("RGB", (20, 16)).save(self.original)
        self.script = self.project / "script.json"
        lines = [{"id": f"L{i}", "text": t} for i, t in enumerate(("开头", "先看左边", "再看右边"), 1)]
        doc = {"track_version": 2, "lines": lines, "materials": [
            {"id": "M7", "from": "L2", "to": "L3", "source": "original.png", "type": "image"}],
            "motion_shots": [{"id": "S1", "from": "L2", "to": "L3", "layout": "lesson-board",
                              "mode": "overlay", "target": "M7", "data": {"title": "继续", "items": [{"text": "保留"}]}}]}
        self.script.write_text(json.dumps(doc))
        P.jsave(self.project / "project.json", {"id": "local", "mode": "talking", "script": "script.json", "aspect": "16x9"})
        P.jsave(self.project / "work/align.json", [
            {"id": f"L{i+1}", "start": i*3, "end": i*3+2, "span_end": i*3+3} for i in range(3)])
        self.body = {"id": "M7", "from": "L2", "to": "L3", "revision": tracks.view(P, "local")["revision"]}

    def call(self, action, **extra):
        return clips.handle(P, "local", {**self.body, "act": action, **extra})

    def apply(self, item, kind):
        before = self.original.read_bytes()
        files=set(self.raw.iterdir())
        self.assertIn(self.original,files)
        self.assertEqual(len(files),2 if item.get("file") else 1)
        result = self.call("apply", token=item["token"], fit="cover")
        clip = result["tracks"]["materials"][0]
        self.assertEqual([clip[k] for k in ("id", "from", "to", "type", "fit")], ["M7", "L2", "L3", kind, "cover"])
        self.assertTrue((self.raw / clip["source"]).is_file())
        if item.get("file"):
            self.assertEqual(item["file"],clip["source"])
            self.assertEqual(files,set(self.raw.iterdir()))
        self.assertEqual(self.original.read_bytes(), before)
        self.assertEqual(result["tracks"]["motion_shots"][0]["target"], "M7")
        self.assertTrue(P.status("local")["tracks_dirty"])
        self.assertFalse((self.project / "work/broll.json").exists())

    def test_image_search_does_not_edit_and_apply_uses_server_candidate(self):
        before = self.script.read_bytes()
        with patch.object(media, "search_pexafy", return_value=[PIC]) as search:
            item = self.call("search_image", query="book")["items"][0]
        self.assertEqual(search.call_args.args[0], "book")
        self.assertEqual(self.script.read_bytes(), before)
        def download(url, out):
            self.assertEqual(url, PIC["url"])
            Image.new("RGB", (32, 20)).save(out, "JPEG")
        with patch.object(media, "download_image", side_effect=download):
            self.apply(item, "image")

    def test_video_search_uses_full_range_and_selected_provider(self):
        with patch.object(media, "search", return_value=[VIDEO]) as search:
            item = self.call("search_video", query="forest")["items"][0]
        search.assert_called_once_with("forest", "16x9", 6.0)
        self.assertEqual(item["site"], "Pixabay")
        sample = self.project / "sample.mp4"
        sample.write_bytes(b"test-video")
        with patch.object(media, "fetch", return_value=sample) as fetch, patch.object(P, "media_dims", return_value=(20, 16)):
            self.apply(item, "video")
        fetch.assert_called_once_with(VIDEO)

    def test_generation_is_preview_only_until_saved(self):
        def write(prompt, **kw):
            Image.new("RGB", (32, 20)).save(kw["out_path"], "PNG")
        with patch.object(ai_image, "generate_image", side_effect=write) as generate:
            item = self.call("ai_image", prompt="深色书桌", confirmed=True)["items"][0]
        self.assertIn("深色书桌", generate.call_args.args)
        self.assertIn("/raw/", item["preview"])
        self.assertIn(item["file"],P.raw_files("local"))
        self.assertTrue((self.raw/item["file"]).is_file())
        self.apply(item, "image")

    def test_ai_video_uses_provider_settings_and_rejects_bad_media(self):
        with patch.object(ai_video, "generate_video", side_effect=lambda prompt, **kw: kw["out_path"].write_bytes(b"video")) as generate:
            with patch.object(P, "media_dims", return_value=(0, 0)), self.assertRaises(ValueError):
                self.call("ai_video", prompt="窗前", confirmed=True)
            with patch.object(P, "media_dims", return_value=(200, 100)):
                item = self.call("ai_video", prompt="窗前", confirmed=True, duration=7)["items"][0]
                self.apply(item, "video")
        self.assertEqual(generate.call_args.kwargs["duration"], 7)
        self.assertEqual(generate.call_args.kwargs["aspect"], "16x9")

    def test_ai_motion_uses_narration_and_renders_to_material_without_replacing_motion(self):
        with patch.object(P, "_generate_custom_html", return_value=("code", "概览")) as generate, \
                patch.object(P, "_render_custom_html_clip", side_effect=lambda *args: args[-1].write_bytes(b"video")), \
                patch.object(P, "media_dims", return_value=(100, 60)):
            item = self.call("ai_motion", prompt="左右比较", confirmed=True)["items"][0]
            self.assertEqual(generate.call_args.args[0]["text"], "先看左边 再看右边")
            self.assertEqual(generate.call_args.args[2], 6.0)
            self.apply(item, "video")

    def test_ai_motion_candidates_can_be_reused_after_closing_the_editor(self):
        import motion_versions as versions
        import delivery_guard
        def gallery():
            view=tracks.view(P,"local")
            return versions.materials(P,"local",P.load("local"),view,P.raw_files("local"))[0]
        def render(*args):
            args[-1].write_bytes(args[3].encode())
        before=delivery_guard.raw_versions(P,"local")
        with patch.object(P,"_generate_custom_html",side_effect=[("one",""),("two","")]), \
                patch.object(P,"_render_custom_html_clip",side_effect=render), \
                patch.object(P,"media_dims",return_value=(100,60)):
            first=self.call("ai_motion",prompt="左",confirmed=True)["items"][0]
            second=self.call("ai_motion",prompt="右",confirmed=True)["items"][0]
        self.assertEqual(before,delivery_guard.raw_versions(P,"local"))
        group=gallery()
        self.assertEqual(len(group["items"]),2)
        self.assertTrue(all("/source-poster?name=" in row["poster"] for row in group["items"]))
        self.assertFalse(any(row["selected"] for row in group["items"]))
        choice={"material":True,"id":"M7","version":first["file"],"revision":group["revision"]}
        with self.assertRaises(ValueError):
            versions.choose(P,"local",{**choice,"version":"original.png"})
        versions.choose(P,"local",choice)
        self.assertEqual(tracks.view(P,"local")["materials"][0]["source"],first["file"])
        self.assertTrue(gallery()["items"][0]["selected"])
        self.assertIn(first["file"],delivery_guard.raw_versions(P,"local"))
        self.assertNotIn(second["file"],delivery_guard.raw_versions(P,"local"))
        self.assertEqual(tracks.view(P,"local")["motion_shots"][0]["target"],"M7")

    def test_motion_timing_uses_the_full_segment_instead_of_renderer_default(self):
        code = '<div id="root"></div><script>window.__timelines={}</script>'
        with patch.object(P,"_generate_custom_html",return_value=(code,"demo")), \
                patch.object(P,"sh"), patch.object(P,"media_dur",return_value=6), \
                patch.object(clips,"_validated",side_effect=lambda p,f,k: (f.write_bytes(b"sample"),".mp4")[1]):
            self.call("ai_motion",prompt="左右比较",confirmed=True)
        data=next((self.project/"work/broll").glob("_html_clip_*/data.json"))
        self.assertEqual(json.loads(data.read_text())["_shot_seconds"], 6)

    def test_unaligned_range_and_bad_search_results(self):
        (self.project/"work/align.json").unlink()
        with patch.object(media, "search", return_value=[VIDEO, {**VIDEO,"url":"https://["},
                                                          {**VIDEO,"id":"../invalid"}]):
            result = self.call("search_video", query="desk")
        self.assertEqual(len(result["items"]),1)
        self.assertEqual(result["seconds"],2.0)
        with self.assertRaises(ValueError):
            self.call("invalid")
        with patch.object(P,"status",return_value={"running":True}), self.assertRaises(ValueError):
            self.call("search_video", query="busy")
        with patch.object(tracks,"view",return_value={"revision":self.body["revision"],
                "lines":[{"id":"L2"},{"id":"L3"}],"motion_shots":[{"id":"M7","from":"L2","to":"L3"}]}), \
                self.assertRaisesRegex(ValueError,"素材轨道"):
            self.call("search_image", query="desk")

    def test_reject_broken_or_unsupported_images_without_touching_source(self):
        before = self.script.read_bytes()
        def bad_image(prompt, **options):
            path = options["out_path"]
            if prompt=="broken":
                path.write_bytes(b"broken")
            elif prompt=="unsupported":
                Image.new("RGB",(32,20)).save(path,"GIF")
        with patch.object(ai_image, "generate_image", side_effect=bad_image):
            for value in ("empty","broken","unsupported"):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    self.call("ai_image",prompt=value,confirmed=True)
        self.assertEqual(self.script.read_bytes(),before)
        self.assertEqual([self.original], list(self.raw.iterdir()))

    def test_clip_prompt_uses_only_selected_lines_and_does_not_generate_assets(self):
        before = self.script.read_bytes()
        tasks = {"search_image": "material_query", "search_video": "material_query",
                 "ai_image": "image_prompt", "ai_video": "image_prompt", "ai_motion": "image_prompt"}
        with patch("ai.chat_json", return_value={"prompt": "  open book  "}) as model, \
                patch.object(clips, "_generate") as generate, patch.object(clips, "_search") as search:
            for mode, task in tasks.items():
                options = {"duration": 9} if mode == "ai_video" else {}
                result = self.call("prompt", mode=mode, input="夜晚", **options)
                self.assertEqual(result, {"ok": True, "prompt": "open book"})
                called, system, message = model.call_args.args
                self.assertEqual(task, called)
                self.assertIn("prompt", system)
                for word in ("先看左边", "再看右边", "夜晚", "16x9"):
                    self.assertIn(word, message)
                self.assertNotIn("开头", message)
                if mode == "ai_video":
                    self.assertIn("9 秒", message)
                if mode == "ai_motion":
                    self.assertIn("6 秒", message)
            self.assertEqual(model.call_count, len(tasks))
            generate.assert_not_called()
            search.assert_not_called()
        self.assertEqual(self.script.read_bytes(), before)
        self.assertEqual(list(self.raw.iterdir()), [self.original])

    def test_clip_prompt_validates_before_call_and_rejects_invalid_outputs(self):
        with patch("ai.chat_json") as model:
            for bad in ({"revision": "stale"}, {"mode": "local"}, {"mode": "ai_video", "duration": 16},
                        {"input": "x"*201}, {"input": 42}, {"id": "S1"}):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    self.call("prompt", **{"mode": "search_image", **bad})
            model.assert_not_called()
            for answer in (None, {}, {"prompt": ["x"]}, {"prompt": " "}, {"prompt": "x"*201}):
                model.return_value = answer
                with self.subTest(answer=answer), self.assertRaises(ValueError):
                    self.call("prompt", mode="search_video")

    def test_invalid_durations_are_rejected_before_generation(self):
        with patch.object(ai_video, "generate_video") as video:
            for length in (1, 16, 4.5, True):
                with self.subTest(duration=length), self.assertRaises(ValueError):
                    self.call("ai_video",prompt="近景",duration=length,confirmed=True)
            video.assert_not_called()
        with patch.object(P,"_generate_custom_html") as motion, patch.object(tracks,"seconds",return_value=(0,301)):
            with self.assertRaises(ValueError):
                self.call("ai_motion",prompt="近景",confirmed=True)
            motion.assert_not_called()

    def test_invalid_requests_never_reach_provider(self):
        with patch.object(P, "_generate_custom_html") as generate:
            for bad in ({"revision": "old"}, {"from": "L9"}, {"id": "../raw"}, {"from": "L3", "to": "L2"},
                        {"id": "new", "from": "L2"}, {"confirmed": False}, {"prompt": ""}, {"id": "S1"}):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    self.call("ai_motion", **{"prompt": "测试", "confirmed": True, **bad})
            generate.assert_not_called()

    def test_wrong_selection_stale_revision_and_forged_url(self):
        with patch.object(media, "search_pexafy", return_value=[PIC]):
            item = self.call("search_image", query="book")["items"][0]
        with patch.object(media, "download_image") as download:
            for bad in ({"from":"L1"}, {"token":"bad"}, {"revision":"wrong"}, {"url":"http://localhost"}):
                with self.assertRaises(ValueError):
                    self.call("apply", **{"token": item["token"], **bad})
            download.assert_not_called()
        self.assertEqual([self.original], list(self.raw.iterdir()))


if __name__ == "__main__":
    unittest.main()
