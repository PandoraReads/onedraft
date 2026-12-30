"""Archive switches to the next visible project, including across editor modes."""
import os
from pathlib import Path
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.parse import quote
from playwright.sync_api import sync_playwright


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["ONEDRAFT_HOME"]=str(Path(tmp)/"home")
        os.environ["ONEDRAFT_DATA_DIR"]=str(Path(tmp)/"data")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"workbench"))
        import server
        from capture import find_chrome
        P=server.P
        with patch.object(P,"PROJECTS",Path(tmp)/"projects"), \
                ThreadingHTTPServer(("127.0.0.1",0),server.H) as httpd,sync_playwright() as pw:
            def create(n,mode):
                pid=P.create(f"项目{n}",mode=mode)
                P.save(pid,{**P.load(pid),"created":f"2026-12-01 10:00:0{n}"})
                return pid
            first,mid,last=create(3,"talking"),create(2,"talking"),create(1,"footage")
            threading.Thread(target=httpd.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(executable_path=find_chrome())
            try:
                page=browser.new_page()
                page.set_default_timeout(7000)
                page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(f"http://127.0.0.1:{httpd.server_port}/?project="+quote(mid))
                page.wait_for_selector("#archive")
                assert page.locator('#projectList .pitem').evaluate_all('nodes=>nodes.map(n=>n.dataset.id)')==[first,mid,last]
                page.click("#archive")
                page.wait_for_selector("#cutArchive")
                assert page.evaluate("state.pid")==last and P.load(mid)["archived"]
                page.click("#cutArchive")
                page.wait_for_selector("#archive")
                assert page.evaluate("state.pid")==first and P.load(last)["archived"]
                page.click("#archive")
                page.wait_for_selector("#projectDetail [data-new-project]")
                assert not page.evaluate("state.pid")
                page.mouse.move(1,320)
                page.wait_for_selector("#plistDock.open",state="attached")
                page.click("#histBtn")
                page.click(f'#projectList [data-id="{mid}"]')
                page.click("#archive")
                page.wait_for_function("state.view==='active' && !document.querySelector('#archive')?.textContent.includes('恢复')")
                assert not P.load(mid)["archived"] and page.evaluate("state.pid")==mid
                assert not errors,errors
            finally:
                browser.close()
                httpd.shutdown()


if __name__=="__main__":
    main()
