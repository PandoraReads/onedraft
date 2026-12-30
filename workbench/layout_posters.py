"""Single local screenshot worker. Its browser closes automatically when idle."""

from concurrent.futures import Future
from pathlib import Path
from queue import Queue, Empty, Full
from threading import Lock, Thread, current_thread
from urllib.parse import unquote, urlsplit
import io
import json
import logging
import os
import tempfile

import layout_cache as cache

_queue = Queue(maxsize=5)
_lock = Lock()
_jobs = {}
_worker = None


def _serve(route, folder):
    url = urlsplit(route.request.url)
    path = unquote(url.path)
    if url.netloc != "preview.invalid" or url.scheme != "https":
        return route.abort()
    if path.startswith("/layout-assets/"):
        file = cache.asset_path(path)
    else:
        file = (folder / path.lstrip("/")).resolve()
        if not file.is_relative_to(folder.resolve()):
            return route.abort()
    if file and file.is_file():
        return route.fulfill(path=file)
    return route.abort()


def _frame(page, duration, hint=None):
    from capture import seek
    from PIL import Image, ImageStat

    page.evaluate("window.__timelines.root.pause().eventCallback('onComplete',null);void 0")
    times = (
        [hint]
        if isinstance(hint, (int, float)) and 0 <= hint <= duration
        else [duration * f for f in (0.65, 0.85, 0.35)]
    )

    def sample(at):
        seek(page, at)
        image = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
        contrast = ImageStat.Stat(image.convert("L")).stddev[0]
        return contrast, image

    # Most templates have completed their entrance at 65%. Retry blank frames.
    best = sample(times[0])
    if best[0] < 10:
        best = max([best, *(sample(t) for t in times[1:])], key=lambda pair: pair[0])
    output = io.BytesIO()
    best[1].save(output, format="WEBP", quality=83)
    return output.getvalue()


def _capture(browser, folder, aspect, duration, hint):
    height = {"16x9": 270, "3x4": 640, "9x16": 853}[aspect]
    page = browser.new_page(
        viewport={"width": 480, "height": height},
        service_workers="block",
        offline=True,
        accept_downloads=False,
    )
    try:
        page.set_default_timeout(5000)
        page.context.route("**/*", lambda route: _serve(route, folder))
        page.goto("https://preview.invalid/index.html")
        page.evaluate("document.fonts.ready")
        return _frame(page, duration, hint)
    finally:
        page.context.close()


def _run():
    global _worker
    try:
        from capture import find_chrome
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=find_chrome())
            try:
                while True:
                    try:
                        folder, args, future = _queue.get(timeout=12)
                    except Empty:
                        with _lock:
                            if not _queue.empty():
                                continue
                            _worker = None
                        return
                    try:
                        with cache.protected(folder):
                            frame = _capture(browser, folder, *args)
                            file = folder / "cover.webp"
                            with tempfile.TemporaryDirectory(dir=folder) as work:
                                staged = Path(work) / "cover.webp"
                                staged.write_bytes(frame)
                                os.replace(staged, file)
                            cache.record(folder.parents[1], folder, cache._manifest(folder))
                            future.set_result(file)
                    except Exception as error:
                        future.set_exception(error)
                    finally:
                        with _lock:
                            _jobs.pop(folder, None)
            finally:
                browser.close()
    except Exception as error:
        logging.warning("动效封面生成不可用 %s", error)
        with _lock:
            if _worker is current_thread():
                while not _queue.empty():
                    folder, _, future = _queue.get_nowait()
                    _jobs.pop(folder, None)
                    future.set_exception(error)
                _worker = None


def poster(base, result, aspect, tdir, busy):
    global _worker
    folder = base / "v2" / Path(result["url"]).parent.name
    file = folder / "cover.webp"
    if file.is_file() and not file.is_symlink() and file.stat().st_size:
        return file
    if busy:
        return None
    meta = tdir / "meta.json"
    hint = json.loads(meta.read_text(encoding="utf-8")).get("poster_time") if meta.is_file() else None
    with _lock:
        future = _jobs.get(folder)
        if not future:
            if file.is_file() and not file.is_symlink() and file.stat().st_size:
                return file
            future = Future()
            try:
                _queue.put_nowait((folder, (aspect, result["duration"], hint), future))
            except Full:
                return None
            _jobs[folder] = future
            if _worker is None:
                _worker = Thread(target=_run, daemon=True, name="layout-posters")
                _worker.start()
    return future.result(timeout=12)
