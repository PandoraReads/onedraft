"""Confirm that submitting a production request cannot silently call a model."""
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
        import flows
        from capture import find_chrome
        class LocalServer(ThreadingHTTPServer):
            request_queue_size=128
        class Handler(server.H):
            def send_file(self,path):
                if not hasattr(server,"OP") and server.ROOT/"projects" in path.parents:
                    path=tmp/"data"/path.relative_to(server.ROOT)
                return super().send_file(path)
        (tmp/"data").mkdir(exist_ok=True)
        with patch.object(server.P,"PROJECTS",tmp/"data/projects"),patch.object(flows,"FDIR",tmp/"flows"), \
             patch.object(flows,"FL",{}),LocalServer(("127.0.0.1",0),Handler) as httpd,sync_playwright() as pw:
            threading.Thread(target=httpd.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(executable_path=find_chrome())
            try:
                page=browser.new_page(viewport={"width":1440,"height":970})
                errors=[]
                page.on("pageerror",lambda err:errors.append(str(err)))
                page.set_default_timeout(8000)
                page.add_init_script("localStorage.setItem('od-ui', JSON.stringify({tab:'home'}))")
                page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
                page.route("**/api/agent/chat",lambda r:r.abort())
                url=f"http://127.0.0.1:{httpd.server_port}"
                page.goto(url)
                page.evaluate("()=>showTab('home')")
                page.wait_for_function("LIB?.video_profiles?.social")
                for text,matched in [("用免费素材做一个 60 秒挖掘机英语启蒙视频。","语言启蒙"),
                    ("介绍乔布斯，做一个电影感人物短片，有时间线和档案照片。","人物纪实"),
                    ("把这个口播视频剪成小红书风格，强字幕、B-roll、卡点转场。","社交短片")]:
                    page.fill("#hmInp",text)
                    page.press("#hmInp","Enter")
                    page.wait_for_selector('#odStudio [type=submit]:enabled')
                    assert page.locator("#hmAgConvScroll #odStudio").is_visible()
                    assert not page.locator("dialog[open]").count()
                    assert page.input_value("#hmInp") == ""
                    assert not page.is_visible("#hmType")
                    assert text in page.inner_text("#odStudio .hm-ag-msg.user")
                    assert matched in page.inner_text(".od-st-summary"),page.inner_text(".od-st-summary")
                    page.evaluate("homeRenderAgentConv()")
                    page.click('#odStudio [data-op=edit]')
                    page.fill('#odStudio [name=text]',text+' 竖屏')
                    assert page.is_disabled('#odStudio [type=submit]')
                    page.click('#odStudio [data-op=plan]')
                    page.wait_for_selector('#odStudio [type=submit]:enabled')
                    assert '竖屏' in page.inner_text('#odStudio .hm-ag-msg.user')
                    assert not flows.FL
                    page.click('#odStudio [data-op=close]')
                    page.wait_for_selector('#odStudio',state='detached')
                    assert page.is_visible('#hmType')
                page.set_viewport_size({"width":420,"height":680})
                page.click('#hmMake')
                page.wait_for_selector('#hmConv #odStudio [name=text]')
                assert page.is_disabled('#odStudio [type=submit]')
                page.click('#odStudio [data-op=close]')
                page.fill('#hmInp',"制作视频，竖版")
                page.press('#hmInp','Enter')
                page.wait_for_selector('#hmConv #odStudio [type=submit]:enabled')
                assert page.locator('#hmAgConvScroll').evaluate("el=>el.scrollWidth <= el.clientWidth + 1")
                page.click('#odStudio [data-op=close]')
                page.set_viewport_size({"width":1440,"height":970})
                src=tmp/"source.mp4"
                server.P.sh(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=480x270:rate=30",
                    "-f","lavfi","-i","sine=frequency=500","-t","3","-c:v","libx264","-c:a","aac",str(src)])
                page.fill("#hmInp","只用本地素材剪成视频，横屏")
                page.press("#hmInp","Enter")
                page.wait_for_selector('#odStudio [type=submit]:enabled')
                page.select_option('#odStudio [name=pace]','strong')
                page.wait_for_selector('#odStudio [type=submit]:enabled')
                assert "强节奏" in page.inner_text(".od-st-summary")
                page.set_input_files('#odStudio [name=video]',str(src))
                page.evaluate("homeRenderAgentConv()")
                assert page.locator('#odStudio [name=video]').evaluate("el=>el.files.length") == 1
                page.click('#odStudio [type=submit]')
                page.wait_for_selector('#odProduction article')
                dock=page.locator('#odProduction')
                assert dock.evaluate("el=>getComputedStyle(el.parentElement).position==='fixed'")
                rect=dock.bounding_box()
                assert rect["width"]<=340 and rect["x"]+rect["width"]>=1400
                page.click('#odProduction [data-op=fold]')
                page.wait_for_selector('#odProduction.folded progress:visible')
                assert dock.bounding_box()["height"]<=56
                page.reload()
                page.wait_for_selector('#odProduction.folded progress:visible')
                page.click('#odProduction [data-op=fold]')
                assert page.is_visible('#odProduction article')
                page.wait_for_selector('#odProduction article:has-text("已完成")',timeout=35000)
                assert not page.locator('#odProduction video').count()
                assert page.locator('#odProduction [data-op=fold]').get_attribute('aria-expanded')=='true'
                page.click('#odProduction [data-op=open]')
                page.wait_for_selector('#cutDesk')
                dock.wait_for(state="hidden")
                assert not page.locator('#odAgPop #odProduction').count()
                page.evaluate("Studio.resume()")
                assert not page.is_visible('#odProduction')
                page.fill("#odAgInput","生成当前项目预览")
                page.press("#odAgInput","Enter")
                page.wait_for_selector('#odStudio [type=submit]:enabled')
                assert "沿用当前项目" in page.inner_text(".od-st-summary")
                assert page.locator("#odAgBody #odStudio").is_visible()
                assert not page.locator("dialog[open]").count()
                assert page.locator('#odAgBody').evaluate("el=>el.scrollWidth <= el.clientWidth + 1")
                page.click('#odStudio [data-op=close]')
                page.click('#odMake')
                page.wait_for_selector('#odAgBody #odStudio [name=text]')
                page.click('#odStudio [data-op=close]')
                assert page.locator('#odStudio').count() == 0
                rows=[{"id":"sample","status":"done","title":"临时测试","updated":"1",
                       "steps":[{"name":"合成","status":"done","msg":"ok"}],"warn":[]}]
                page.route("**/api/agent/studio",lambda route:route.fulfill(json={"tasks":rows}))
                page.evaluate("Studio.resume()")
                page.click('#odProduction [data-op=dismiss]')
                page.evaluate("Studio.resume()")
                assert not dock.is_visible()
                rows[0]={**rows[0],"id":"another"}
                page.clock.install()
                page.evaluate("Studio.resume()")
                page.hover('#odProduction article')
                page.clock.run_for(8500)
                assert dock.is_visible()
                page.click('#odProduction summary')
                page.mouse.move(10,10)
                page.clock.run_for(8500)
                assert dock.is_visible()
                page.click('#odProduction [data-op=fold]')
                assert dock.bounding_box()["width"]<=270
                page.mouse.move(10,10)
                page.clock.run_for(8500)
                assert not dock.is_visible()
                page.evaluate("Studio.resume()")
                assert not dock.is_visible()
                rows[0]={**rows[0],"id":"error","status":"error"}
                page.evaluate("Studio.resume()")
                page.clock.run_for(9000)
                assert dock.is_visible()
                rows.extend([{**rows[0],"id":"active","status":"running","steps":[{"name":"检查","status":"run","msg":""}]},
                             {**rows[0],"id":"finished","status":"done"}])
                page.evaluate("Studio.resume()")
                assert page.locator('#odTaskList article').count()==3
                page.clock.run_for(9000)
                assert page.locator('#odTaskList article[data-id=active]').count()==1
                assert page.locator('#odTaskList article[data-id=error]').count()==1
                assert page.locator('#odTaskList article[data-id=finished]').count()==0
                assert not errors,errors
            except Exception:
                print(errors,page.locator('#odStudio,#odProduction').all_text_contents())
                raise
            finally:
                browser.close()
                httpd.shutdown()


if __name__=="__main__":
    test_editor()
