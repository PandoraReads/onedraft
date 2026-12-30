"""Exercise the production card across reloads with isolated task and model state."""
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
import sys
import tempfile
import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["ONEDRAFT_HOME"]=str(Path(tmp)/"home")
        os.environ["ONEDRAFT_DATA_DIR"]=str(Path(tmp)/"data")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"workbench"))
        import server
        import studio
        import flows
        import tts
        from capture import find_chrome
        routes={k:{"id":"alpha","name":"Alpha","kind":"cli","stamp":"fixture"} for k in studio.MODEL_TASKS}
        models={**routes,"titles":{**routes["titles"],"id":"beta","name":"Beta"}}
        with patch.object(flows,"FL",{}),patch.object(flows,"FDIR",Path(tmp)/"flows"), \
                patch.object(flows,"_kick"),patch.object(studio,"routes",return_value=models), \
                patch.object(tts,"active_provider",return_value="minimax"), \
                patch.object(tts,"cfg",return_value={"default_voice":"Test","key":"fixture"}), \
                ThreadingHTTPServer(("127.0.0.1",0),server.H) as httpd,sync_playwright() as pw:
            threading.Thread(target=httpd.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(executable_path=find_chrome())
            try:
                page=browser.new_page(viewport={"width":1400,"height":950})
                page.set_default_timeout(8000)
                page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
                page.route("**/api/agent/chat",lambda r:r.abort())
                errors=[]
                page.on("pageerror",lambda err:errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{httpd.server_port}")
                def field(key):
                    return page.locator(f'#odStudio [name="{key}"]')
                def ready():
                    page.wait_for_selector('#odStudio [type=submit]:enabled')
                def open_form(text):
                    page.evaluate("()=>showTab('home')")
                    page.wait_for_function("LIB?.video_profiles?.social")
                    page.fill("#hmInp",text)
                    page.press("#hmInp","Enter")
                    ready()
                open_form("做一个英语知识视频")
                field("text_cli").select_option("beta")
                ready()
                field("voice").select_option("local")
                ready()
                field("visual").check()
                page.click("#odStudio [type=submit]")
                page.wait_for_selector("#odStudio",state="detached")
                assert len(flows.FL)==1
                page.reload()
                open_form("再做一个中文知识视频")
                assert field("text_cli").input_value()=="beta"
                assert field("voice").input_value()=="local"
                assert not field("visual").is_checked()
                assert "Beta" in page.inner_text("#odStudio .od-st-summary")
                field("text_cli").select_option("alpha")
                ready()
                page.click('#odStudio [data-op=close]')
                page.click("#hmMake")
                field("text_cli").wait_for()
                assert field("text_cli").input_value()=="beta"
                page.click('#odStudio [data-op=close]')
                open_form("离线做一个视频")
                assert field("policy").input_value()=="local"
                page.click('#odStudio [data-op=close]')
                open_form("做一个汉字视频")
                field("policy").select_option("metered")
                ready()
                field("voice").select_option("service")
                ready()
                field("charge").check()
                field("speech").check()
                page.click("#odStudio [type=submit]")
                page.wait_for_selector("#odStudio",state="detached")
                page.reload()
                open_form("做一个动物视频")
                assert field("policy").input_value()=="metered"
                assert field("voice").input_value()=="service"
                assert not field("charge").is_checked() and not field("speech").is_checked()
                field("policy").select_option("subscription")
                ready()
                assert field("text_cli").input_value()=="beta"
                assert not errors,errors
            finally:
                browser.close()
                httpd.shutdown()


if __name__=="__main__":
    main()
