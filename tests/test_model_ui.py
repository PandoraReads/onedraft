"""Exercise the real settings/API on a disposable loopback server."""

import json
import os
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class LocalServer(ThreadingHTTPServer):
    # Match the workbench burst of stylesheets and scripts during the initial load.
    request_queue_size = 128


def check_surfaces(page):
    def translucent(selector):
        item = page.locator(selector).first
        item.wait_for()
        page.wait_for_function("""selector => {
            const el = document.querySelector(selector)
            if (!el) return false
            const bg = getComputedStyle(el).backgroundColor
            return bg.startsWith("rgba(") && bg !== "rgba(0, 0, 0, 0)"
        }""", arg=selector)

    card = dict(id="topic", stage="选题", stage_auto="选题", topic="如何看懂一句话", titles=[], covers=[], cover_plan={},
                platform=[], projects=[], publish=[], links={}, aspect="16x9")
    page.route("**/api/drafts", lambda r: r.fulfill(json={
        "cards": [card], "stages": ["选题", "创作中", "待发布", "已发布"], "platforms": []}))
    for theme in ("garden", "studio"):
        if page.get_attribute("html", "data-theme") != theme:
            page.click("#themeTog")
        page.click("nav [data-tab=presets]")
        for selector in ("#ps-ai .aiprov", ".mr-defaults", ".mr-card", "#pnavUpdBtn"):
            translucent(selector)
        for tab, target, switch in (("drafts", ".dgrid .dfc", "#dStage"),
                                    ("review", ".rv-kpi", ".rv-seg"),
                                    ("breakdowns", "#bdIngest", "#bdiSrc")):
            page.click(f"nav [data-tab={tab}]")
            translucent(target)
            page.wait_for_function("""selector => {
                const el = document.querySelector(selector)
                if (!el) return false
                const current = el.querySelector("button.on")
                const idle = el.querySelector("button:not(.on)")
                const active = getComputedStyle(current).backgroundColor
                return active !== "rgb(255, 255, 255)" && active !== getComputedStyle(idle).backgroundColor
            }""", arg=switch)
        page.click("#bdiSrc [data-s=getnote]")
        translucent("#bdiGn")
        page.click("#bdiSrc [data-s=link]")
        translucent("#bdiLink")
        page.set_viewport_size({"width": 768, "height": 900})
        assert page.locator("#bdIngest").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        page.set_viewport_size({"width": 1500, "height": 1150})


@patch.dict(os.environ)
def test_models():
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        os.environ.update(ONEDRAFT_DATA_DIR=str(tmp / "data"), ONEDRAFT_HOME=str(tmp / "home"))
        sys.path.insert(0, str(ROOT / "workbench"))
        import server
        import ai
        from capture import find_chrome

        conf = tmp / "ai.json"
        conf.write_text(
            json.dumps(
                {
                    "providers": {
                        "text": {"name": "订阅 A", "kind": "cli", "model": "文本模型", "vision": True},
                        "visual": {
                            "name": "套餐 B",
                            "group": "coding_plan",
                            "vision": True,
                            "model": "多模态",
                            "base_url": "mock",
                        },
                    },
                    "tasks": {"voice": "text", "director": "text", "deep": "visual", "motion": "text"},
                }
            )
        )
        with (
            patch.multiple(ai, CONF_DIR=tmp, CONF=conf, USAGE=tmp / "usage"),
            patch.object(ai, "key_of", return_value=("mock", "mock")),
            patch.object(ai, "resolve_cli", return_value=(True, "mock")),
            patch.object(ai, "_post", side_effect=AssertionError) as transport,
            patch.object(ai, "_chat_cli", side_effect=AssertionError) as cli,
            patch.object(server.P, "PROJECTS", tmp),
            LocalServer(("127.0.0.1", 0), server.H) as httpd,
            sync_playwright() as pw,
        ):
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            browser = pw.chromium.launch(executable_path=find_chrome())
            try:
                page = browser.new_page(viewport={"width": 1500, "height": 1150})
                errors = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.set_default_timeout(5000)
                page.add_init_script("localStorage.setItem('od-tab','presets')")
                page.route("**/api/update/check*", lambda r: r.fulfill(json={}))
                url = f"http://127.0.0.1:{httpd.server_port}"
                page.goto(url)
                page.click('.pnav [href="#ps-ai"]')
                page.wait_for_selector("#modelRoutes select")
                assert page.locator("[data-field=groups]").count() == 7
                assert not page.locator("[data-id=vision] option[value=text]").count()
                page.select_option("[data-id=plan]", "visual")
                page.wait_for_selector('#mrSteps strong:has-text("套餐 B")')
                assert "订阅 A" in page.locator("#mrSteps strong").nth(1).inner_text()
                if os.environ.get("MODEL_SCREENSHOT"):
                    page.locator("#modelRoutes").screenshot(path=os.environ["MODEL_SCREENSHOT"])
                page.locator("#modelRoutes summary").filter(has_text="日常辅助").first.click()
                page.select_option("[data-id=captions_polish]", "visual")
                page.select_option("#mrScenario", label="字幕精修与翻译")
                page.wait_for_selector('#mrSteps strong:has-text("套餐 B")')
                assert "订阅 A" in page.locator("#mrSteps strong").nth(1).inner_text()
                assert not (tmp / "usage").exists()
                page.click("#aiSave")
                page.wait_for_selector('#aiSaveMsg :text("AI 设置已保存")')
                assert page.input_value("[data-id=plan]") == "visual"
                assert ai.config()["tasks"]["captions_polish"] == "visual"
                assert ai.config()["tasks"]["director"] == "text"
                assert ai.config()["tasks"]["director_vision"] == ""
                assert page.request.post(url + "/api/ai/preview", data={"routing": {}}).status == 400
                assert (
                    page.request.post(
                        url + "/api/ai/config", data={}, headers={"Origin": "https://invalid.example"}
                    ).status
                    == 403
                )
                page.locator("#modelRoutes summary").filter(has_text="日常辅助").first.click()
                page.click("[data-reset=assist]")
                page.click("#odCancel")
                assert page.input_value("[data-id=captions_polish]") == "visual"
                page.click("[data-reset=assist]")
                page.click("#odAccept")
                assert page.input_value("[data-id=captions_polish]") == ""
                page.select_option("[data-id=vision]", "")
                page.select_option("#mrScenario", label="自由 HTML 动效")
                page.wait_for_selector('#mrSteps strong:has-text("未指定模型")')
                check_surfaces(page)
                assert not errors, errors
                cli.assert_not_called()
                transport.assert_not_called()
            finally:
                browser.close()
                httpd.shutdown()


if __name__ == "__main__":
    test_models()
