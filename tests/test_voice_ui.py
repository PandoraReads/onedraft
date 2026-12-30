"""Check both narration entry points in an isolated workbench, with no synthesis."""
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.parse import quote

from playwright.sync_api import sync_playwright
from test_cut_delivery import P


def main():
    import server
    import tts
    from capture import find_chrome
    cfg={"key":"fixture","default_voice":"speakerA","voices":[{"id":"speakerA","name":"音色 A"}]}
    with TemporaryDirectory() as tmp, patch.object(P,"PROJECTS",Path(tmp)), \
            patch.object(tts,"active_provider",return_value="minimax"), patch.object(tts,"cfg",return_value=cfg), \
            patch.object(tts,"synthesize",side_effect=AssertionError("Unexpected synthesis")) as service, \
            ThreadingHTTPServer(("127.0.0.1",0),server.H) as httpd, sync_playwright() as pw:
        pid=P.create("音色重选",mode="tts")
        name="本机配音-1234567890ab.wav"
        src=P.pdir(pid)/"raw"/name
        src.write_bytes(b"fixture")
        P.save(pid,{**P.load(pid),"voice_audio":name,"voice":"speakerA","from_flow":"studio-fixture"})
        threading.Thread(target=httpd.serve_forever,daemon=True).start()
        base=f"http://127.0.0.1:{httpd.server_port}"
        browser=pw.chromium.launch(executable_path=find_chrome())
        try:
            page=browser.new_page(viewport={"width":1440,"height":960})
            errors=[]
            page.on("pageerror",lambda err:errors.append(str(err)))
            page.set_default_timeout(10000)
            page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
            page.route("**/api/media/config",lambda r:r.fulfill(json={"tts_provider":"minimax",
                       "minimax":{"default_voice":"speakerA","voices":cfg["voices"]}}))
            page.route("**/api/agent/chat",lambda r:r.abort())
            page.route("**/api/agent/studio",lambda r:r.continue_() if r.request.post_data_json["act"]!="start" else r.abort())
            page.goto(base)
            page.evaluate("()=>showTab('home')")
            page.wait_for_function("LIB?.video_profiles?.social")
            page.fill("#hmInp","做一个二十秒的科普视频")
            page.press("#hmInp","Enter")
            page.wait_for_selector('#odStudio [type=submit]:enabled')
            selector='#odStudio [name=voice]'
            assert page.input_value(selector)=="service"
            assert "音色 A" in page.inner_text(selector)
            assert not page.is_checked("#odStudio [name=speech]")
            page.click("#odStudio [type=submit]")
            assert "付费范围" in page.inner_text("#odStudio")
            page.select_option(selector,"local")
            page.wait_for_selector('#odStudio [type=submit]:enabled')
            assert page.input_value(selector)=="local"
            page.goto(base+"/?project="+quote(pid))
            voice=page.locator('select[data-k="voice"]')
            speed=page.locator('select[data-k="voice_speed"]')
            voice.wait_for()
            assert name in voice.locator("option:checked").inner_text()
            assert speed.is_disabled()
            voice.select_option("speakerA")
            page.click("#odCancel")
            page.wait_for_function("""()=>document.querySelector('select[data-k="voice"] option:checked')?.disabled""")
            assert P.load(pid)["voice_audio"]==name
            voice.select_option("speakerA")
            with page.expect_response("**/update"):
                page.click("#odAccept")
            page.wait_for_selector('select[data-k="voice_speed"]:enabled')
            assert P.load(pid)["voice"]=="speakerA" and not P.load(pid)["voice_audio"]
            assert voice.input_value()=="speakerA" and src.read_bytes()==b"fixture"
            assert not errors,errors
            service.assert_not_called()
        finally:
            browser.close()
            httpd.shutdown()


if __name__=="__main__":
    main()
