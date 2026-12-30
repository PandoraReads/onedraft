"""Layout preview integration tests. All writes are isolated from real projects."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import json
import os
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workbench"))


class LayoutCache(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(
            patch.dict(
                os.environ, ONEDRAFT_HOME=str(self.root / "home"), ONEDRAFT_DATA_DIR=str(self.root / "data")
            )
        )
        import server

        self.server = server
        self.base = self.root / "preview"
        self.enterContext(patch.object(server, "PREVIEW", self.base))

    def render(self, data=None, style="neo-brutal", aspect="16x9"):
        return self.server.preview_page("hero-stat", style, aspect, data or {"number": "42"})

    def test_same_key_concurrent_then_warm(self):
        with patch.object(self.server, "build_page", wraps=self.server.build_page) as build:
            with ThreadPoolExecutor(10) as pool:
                results = list(pool.map(lambda i: self.render(), range(10)))
            self.assertEqual(len(set(results)), 1)
            path = next(self.base.rglob("index.html"))
            stamp = path.stat().st_mtime_ns
            self.assertEqual(self.render(), results[0])
            self.assertEqual(path.stat().st_mtime_ns, stamp)
            self.assertEqual(build.call_count, 1)
            self.assertNotIn("?v=", results[0][0])
            self.assertIn("/layout-assets/", path.read_text())
            self.assertFalse(list(self.base.rglob("fonts")))
            self.assertFalse(list(self.base.rglob("gsap.min.js")))
            (path.parent / "vars.js").unlink()
            self.assertEqual(self.render(), results[0])
            self.assertEqual(build.call_count, 2)

    def test_combinations_and_reset(self):
        first = self.render({"number": "43", "title": "a"})
        self.assertEqual(first, self.render({"title": "a", "number": "43"}))
        self.assertNotEqual(first, self.render({"number": "43", "title": "b"}))
        self.assertNotEqual(self.render(), self.render(aspect="3x4"))
        self.assertEqual(self.render(style="retired"), self.render(style="handdrawn-notes"))
        for n in range(100):
            self.render({"number": str(n)})
        self.assertFalse(list(self.base.rglob("fonts")))
        self.assertLess(sum(f.stat().st_size for f in self.base.rglob("*") if f.is_file()), 10 << 20)

    def test_failed_build_retries(self):
        with patch.object(self.server, "build_page", side_effect=OSError("full")):
            with self.assertRaises(OSError):
                self.render()
        self.assertFalse(list(self.base.rglob("index.html")))
        self.assertTrue(self.render()[0])

    def test_sources_and_eviction(self):
        import layout_cache as cache

        css = self.root / "style.css"
        css.write_text("a")
        tdir = ROOT / "motion/templates/hero-stat"
        key = cache.key_for(tdir, css, "16x9", {}, "test", ())
        css.write_text("b")
        self.assertNotEqual(key, cache.key_for(tdir, css, "16x9", {}, "test", ()))
        self.assertNotEqual(key, cache.key_for(tdir, css, "16x9", {}, "test2", ()))
        legacy = self.base / "hero-stat_123456abcdef"
        legacy.mkdir(parents=True)
        (legacy / "index.html").write_text("keep")
        self.render()
        self.render(aspect="3x4")
        root = self.base / "v2"
        folders = list(root.iterdir())
        (folders[0] / "user.txt").write_text("keep")
        cache.trim(self.base, limit=1, target=0, grace=0)
        self.assertTrue((folders[0] / "user.txt").is_file())
        self.assertFalse(folders[1].exists())
        self.assertEqual((legacy / "index.html").read_text(), "keep")
        self.assertEqual(cache.stats(self.base, legacy=True)["legacy"], 1)

    def test_browser_failure_releases_queued_work(self):
        from concurrent.futures import Future
        from queue import Queue
        import layout_posters as posters

        pending = Queue()
        future = Future()
        pending.put((self.base, (), future))
        with (
            patch.object(posters, "_worker", threading.current_thread()),
            patch.object(posters, "_queue", pending),
            patch.object(posters, "_jobs", {self.base: future}),
            patch("playwright.sync_api.sync_playwright", side_effect=OSError("unavailable")),
            self.assertLogs(level="WARNING"),
        ):
            posters._run()
            self.assertFalse(posters._jobs)
            self.assertIsNone(posters._worker)
            self.assertTrue(pending.empty())
            self.assertIsInstance(future.exception(timeout=1), OSError)

    def test_quota_defers_new_entries_and_removes_oldest(self):
        import layout_cache as cache
        from unittest.mock import Mock

        first = self.render()[0]
        folder = self.base / "v2" / Path(first).parent.name
        with patch.object(cache, "LIMIT", 1), patch.object(cache, "Timer", Mock()) as timer:
            self.render(aspect="3x4")
            timer.return_value.start.assert_called_once()
            self.assertTrue(folder.exists())
            cache._deferred_trim(self.base)
        self.assertEqual(cache.stats(self.base)["count"], 2)
        cache.trim(self.base, limit=1, target=cache.stats(self.base)["bytes"] - 1, grace=0)
        self.assertFalse(folder.exists())
        self.assertEqual(cache.stats(self.base)["count"], 1)

    def test_worker_survives_failure_and_releases_browser(self):
        from concurrent.futures import Future
        from queue import Empty
        from unittest.mock import Mock
        import layout_posters as posters

        url, _ = self.render()
        folder = self.base / "v2" / Path(url).parent.name
        first, second = Future(), Future()
        queue = Mock()
        queue.get.side_effect = [(folder, (), first), (folder, (), second), Empty()]
        queue.empty.return_value = True
        with (
            patch.object(posters, "_worker", threading.current_thread()),
            patch.object(posters, "_queue", queue),
            patch.object(posters, "_jobs", {folder: first}),
            patch.object(posters, "_capture", side_effect=[ValueError("frame"), b"new"]),
            patch("playwright.sync_api.sync_playwright") as start,
        ):
            posters._run()
            self.assertIsInstance(first.exception(timeout=1), ValueError)
            self.assertEqual(second.result(timeout=1).read_bytes(), b"new")
            self.assertIsNone(posters._worker)
            start.return_value.__enter__.return_value.chromium.launch.return_value.close.assert_called_once()

    def test_covers_are_local_and_reused(self):
        from PIL import Image
        import layout_posters
        import layout_cache

        result = self.server.layout_request({"name": "hero-stat", "aspect": "3x4"})
        args = (self.base, result, "3x4", self.server.preview_template("hero-stat"))
        self.assertIsNone(layout_posters.poster(*args, True))
        with patch.object(layout_posters, "_capture", wraps=layout_posters._capture) as capture:
            with ThreadPoolExecutor(5) as pool:
                files = list(pool.map(lambda i: layout_posters.poster(*args, False), range(5)))
            self.assertEqual(capture.call_count, 1)
            self.assertEqual(layout_posters.poster(*args, True), files[0])
        with Image.open(files[0]) as image:
            self.assertEqual(image.size, (480, 640))
            self.assertGreater(len(image.getcolors(maxcolors=480 * 640)), 8)
        folder = files[0].parent
        with layout_cache.protected(folder):
            layout_cache.trim(self.base, limit=1, target=0, grace=0)
            self.assertTrue(files[0].exists())
        layout_cache.trim(self.base, limit=1, target=0, grace=0)
        self.assertFalse(folder.exists())

    def test_safe_paths_and_reload(self):
        import layout_cache as cache

        self.assertIsNone(cache.asset_path("/layout-assets/" + cache.assets_version() + "/../config.json"))
        result = self.render()
        cache._sizes.cache_clear()
        self.assertEqual(cache.stats(self.base)["count"], 1)
        with patch.object(self.server, "build_page", side_effect=AssertionError):
            self.assertEqual(result, self.render())
        file = next(self.base.rglob("vars.js"))
        file.unlink()
        file.symlink_to(Path(__file__))
        with self.assertRaises(ValueError):
            self.render()
        cache.trim(self.base, limit=0, target=0, grace=0)
        self.assertTrue(file.is_symlink())

    def test_http(self):
        srv = self.enterContext(self.server.Server(("127.0.0.1", 0), self.server.H))
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(srv.shutdown)
        origin = f"http://127.0.0.1:{srv.server_port}"

        def request(route, payload=None, host=origin):
            data = json.dumps(payload).encode() if payload is not None else None
            return urlopen(
                Request(origin + route, data, {"Content-Type": "application/json", "Origin": host}),
                timeout=15,
            )

        catalog = json.load(request("/api/library?section=layouts"))
        self.assertEqual(set(catalog), {"layouts", "intents", "styles"})
        self.assertIn("hero-stat", {lay["name"] for lay in catalog["layouts"]})
        route = "/api/preview-layout"
        item = {"name": "hero-stat", "aspect": "3x4"}
        result = json.load(request(route, item))
        self.assertIn("data", result)
        self.assertEqual(result, json.load(request(route, item)))
        self.assertEqual(json.load(request("/api/layout-cache"))["count"], 1)
        import re

        page = request(result["url"]).read().decode()
        for url in re.findall(r'["\'](/layout-assets/[^"\']+)["\']', page):
            self.assertIn("immutable", request(url).headers["Cache-Control"])
        for bad in (
            {"name": "../test"},
            {"name": "hero-stat", "example": "../../bad"},
            {"name": "hero-stat", "aspect": "bad"},
            {"name": "hero-stat", "data": []},
        ):
            with self.assertRaises(HTTPError) as error:
                request(route, bad)
            self.assertEqual(error.exception.code, 400)
        with self.assertRaises(HTTPError) as error:
            request("/api/layout-cache", {"act": "clear"}, "https://invalid.example")
        self.assertEqual(error.exception.code, 403)
        self.assertEqual(json.load(request("/api/layout-cache", {"act": "clear"}))["count"], 0)


if __name__ == "__main__":
    unittest.main()
