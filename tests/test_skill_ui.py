"""Exercise local-only skill editing on a disposable OneDraft server."""
import json
import os
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]


@patch.dict(os.environ)
def test_editor():
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        os.environ["ONEDRAFT_DATA_DIR"]=str(tmp/"data")
        os.environ["ONEDRAFT_HOME"]=str(tmp/"home")
        sys.path.insert(0,str(ROOT/"workbench"))
        import server
        import skill_library as S
        from capture import find_chrome
        class LocalServer(ThreadingHTTPServer):
            request_queue_size = 128
        with patch.object(S,"STATE",tmp/"test.json"),patch.object(server.P,"PROJECTS",tmp), \
             LocalServer(("127.0.0.1",0),server.H) as httpd,sync_playwright() as pw:
            worker=threading.Thread(target=httpd.serve_forever,daemon=True)
            worker.start()
            browser=pw.chromium.launch(executable_path=find_chrome())
            try:
                page=browser.new_page(viewport={"width":1440,"height":970})
                errors=[]
                page.on("pageerror",lambda err:errors.append(str(err)))
                page.set_default_timeout(7000)
                page.add_init_script("localStorage.setItem('od-ui', JSON.stringify({tab:'presets'}))")
                page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
                url=f"http://127.0.0.1:{httpd.server_port}"
                page.goto(url)
                page.evaluate("()=>showTab('presets')")
                page.click('.pnav [href="#ps-skills"]')
                page.click('[data-skill-id="continuity"]')
                assert "同一对象" in page.inner_text("#skDetail")
                if os.environ.get("SKILL_PREVIEW"):
                    page.locator("#ps-skills").screenshot(path=os.environ["SKILL_PREVIEW"])
                page.click("#skPreview")
                page.select_option("#skTryType","tutorial")
                page.fill("#skSample","演示英语阅读软件")
                page.click("#skRun")
                page.wait_for_selector("#skResult [data-used]")
                assert "教程导演" in page.inner_text("#skResult")
                assert "外语" in page.inner_text("#skResult")
                assert "Vlog 导演" not in page.inner_text("#skResult")
                page.click("#skDone")
                page.click("#skToggle")
                page.wait_for_selector('#skDetail [aria-checked="false"]')
                assert not S.get("continuity")["enabled"]
                page.click("#skToggle")
                page.wait_for_selector('#skDetail [aria-checked="true"]')
                page.click("#skEdit")
                page.fill("#skBody",page.input_value("#skBody")+"\n多保留一拍")
                page.click("#skApply")
                page.wait_for_selector("#skHistory")
                assert S.get("continuity")["version"]==2
                page.click("#skRestore")
                page.click("#odAccept")
                page.wait_for_function("()=>document.querySelector('#skDetail').innerText.includes('v3')")
                assert "多保留一拍" not in S.get("continuity")["body"]
                page.set_input_files("#skFile",{"name":"SKILL.md","mimeType":"text/markdown",
                                     "buffer":"---\nname: 试用规则\n---\n测试 <img src=x onerror=alert()>".encode()})
                page.click("#skApply")
                page.wait_for_selector('#skDetail [aria-checked="false"]')
                assert not page.locator("#skDetail img").count()
                assert "试用规则" in page.inner_text("#skDetail")
                page.click("#skToggle")
                page.click("#odAccept")
                page.wait_for_selector('#skDetail [aria-checked="true"]')
                page.click("#skRemove")
                page.click("#odCancel")
                assert "试用规则" in page.inner_text("#skDetail")
                page.click("#skRemove")
                page.click("#odAccept")
                page.wait_for_function("()=>!document.querySelector('#skList').innerText.includes('试用规则')")
                page.reload()
                page.wait_for_selector("#skSearch")
                page.fill("#skSearch","连续性")
                page.click('[data-skill-id="continuity"]')
                assert "v3" in page.inner_text("#skDetail")
                assert page.request.post(url+"/api/director-skills",data={},headers={"Origin":"https://invalid.example"}).status==403
                assert not errors,errors
            finally:
                browser.close()
                httpd.shutdown()
                worker.join()


if __name__=="__main__":
    test_editor()
