"""Exercise real local analysis, scoped settings and timeline controls in Chromium."""
import os
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote

from playwright.sync_api import sync_playwright
from test_cut_delivery import P, media, assembly


def main():
    from test_music_analysis import Music
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["ONEDRAFT_HOME"]=str(Path(tmp)/"home")
        os.environ["ONEDRAFT_DATA_DIR"]=str(Path(tmp)/"data")
        import server
        from capture import find_chrome
        class Local(ThreadingHTTPServer):
            request_queue_size=64
        folder=Path(tmp)/"projects"
        with patch.object(P,"PROJECTS",folder),Local(("127.0.0.1",0),server.H) as httpd,sync_playwright() as pw:
            pid=P.create("本地卡点测试",mode="footage",video_type="vlog")
            P.delivery.update(P,pid,{"pace":"music"})
            raw=P.pdir(pid)/"raw"
            media(raw)
            fixture=Music()
            fixture.setUp()
            try:
                (raw/"bgm.wav").write_bytes(fixture.path.read_bytes())
            finally:
                fixture.doCleanups()
            def call(act,state=None,**data):
                return assembly.handle(P,pid,{"act":act,"revision":(state or {}).get("revision"),**data})
            state=call("scan",call("view"))
            proposal=call("local",state,target=6,music="bgm.wav")["proposal"]
            assert proposal["sounds"][0]["role"]=="music"
            call("save",state,plan=proposal)
            threading.Thread(target=httpd.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(executable_path=find_chrome())
            try:
                page=browser.new_page(viewport={"width":1380,"height":900})
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
                page.set_default_timeout(12000)
                base=f"http://127.0.0.1:{httpd.server_port}"
                page.goto(base+"/?project="+quote(pid))
                page.wait_for_selector(".od-beat-map svg path[d]:not([d=''])")
                page.click(".od-beat-toggle")
                assert page.locator(".od-beat-map svg").count()==0
                page.click(".od-beat-toggle")
                page.click("[data-snap]")
                assert page.get_attribute("[data-snap]","aria-pressed")=="true"
                with page.expect_response("**/api/music-analysis") as result:
                    page.click("[data-retry]")
                assert len(result.value.json()["beats"])>=8
                page.wait_for_selector(".od-beat-map svg")
                assert page.evaluate("""()=>{
                  const clips=['a','b'].map(source=>({source,in:0,out:3,basis:'scene',volume:0}));
                  const snapped=MusicUI.snapClips(clips,1,{},{}),cut=Math.round(90/snapped[0].speed);
                  return cut===93 && cut+Math.round(90/snapped[1].speed)===180 &&
                   MusicUI.snapClips([{...clips[0],locks:['video']},clips[1]],1,{},{} )[0].speed===undefined
                }""")
                if os.environ.get("MUSIC_SCREEN"):
                    page.locator("#cutDesk .tl-card").screenshot(path=os.environ["MUSIC_SCREEN"])
                page.click("nav [data-tab=presets]")
                page.wait_for_selector(".od-music-settings [data-mode]")
                if page.is_enabled(".od-music-settings [data-mode]"):
                    page.click(".od-music-settings [data-mode]")
                    page.wait_for_selector(".od-music-settings button:has-text('启用模型')")
                    page.click(".od-music-settings [data-mode]")
                    page.wait_for_selector(".od-music-settings button:has-text('停用模型')")
                page.click(".od-music-settings [data-clear]")
                page.wait_for_selector(".od-music-settings [data-clear]:disabled")
                assert not errors,errors
            finally:
                browser.close()
                httpd.shutdown()


if __name__=="__main__":
    main()
