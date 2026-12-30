"""Check the home composer in both themes without sending a model request."""
import os
from pathlib import Path
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright


def check(page):
    page.wait_for_selector("#hmModelSel option[value=beta]", state="attached")
    for theme in ("garden", "studio"):
        page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
        page.select_option("#hmDur", "auto")
        page.select_option("#hmModelSel", "beta")
        assert page.evaluate("HOME.provider") == "beta"
        for width in (1440, 1080, 768, 390):
            page.set_viewport_size({"width": width, "height": 850})
            page.evaluate("document.fonts.ready")
            row = page.locator(".hm-foot")
            assert row.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
            if width >= 1080:
                assert row.bounding_box()["height"] <= 46
                assert page.locator("#hmGo").bounding_box()["height"] <= 36
                assert page.locator("#hmModelSel").bounding_box()["width"] > 100
        metrics = row.locator("select").evaluate_all("""controls => controls.map(el => {
            const style = getComputedStyle(el), shell = getComputedStyle(el.parentElement)
            return [style.borderWidth, shell.borderWidth, shell.backgroundColor,
                    shell.borderRadius, shell.height, style.fontSize]
        })""")
        assert len(metrics) == 5 and all(m == metrics[0] for m in metrics), metrics
        assert metrics[0][:2] == ["0px", "0px"]
        for selector in ("#hmRec", "#hmAspect"):
            assert page.locator(selector).evaluate(
                "el => el.hasAttribute('aria-label') && !el.previousSibling?.textContent.trim()")
        page.set_viewport_size({"width": 1080, "height": 850})
        page.select_option("#hmDur", "custom")
        assert page.locator("#hmDurCustom").is_visible()
        assert row.bounding_box()["height"] <= 46
        assert page.locator("#hmModelSel").bounding_box()["width"] > 100
        assert row.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        page.select_option("#hmModelSel", "")
        assert page.evaluate("HOME.provider") == ""
        page.evaluate("document.querySelector('.hm-hero').classList.add('chatting')")
        assert page.locator("#hmModelSel").is_visible()
        page.evaluate("document.querySelector('.hm-hero').classList.remove('chatting')")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(ONEDRAFT_HOME=tmp, ONEDRAFT_DATA_DIR=str(Path(tmp) / "data"))
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
        import server
        from capture import find_chrome
        with server.Server(("127.0.0.1", 0), server.H) as httpd, sync_playwright() as pw:
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            browser = pw.chromium.launch(executable_path=find_chrome())
            try:
                page = browser.new_page()
                page.set_default_timeout(6000)
                page.route("**/api/update/check*", lambda r: r.fulfill(json={}))
                page.route("**/api/ai/config", lambda r: r.fulfill(json={
                    "providers": {"beta": {"kind": "cli", "name": "Long model name",
                                           "model": "long-v1", "cli_found": True}},
                    "tasks": {"project_agent": "beta"}}))
                page.goto(f"http://127.0.0.1:{httpd.server_port}")
                check(page)
            finally:
                browser.close()
                httpd.shutdown()


if __name__ == "__main__":
    main()
