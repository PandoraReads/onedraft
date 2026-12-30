"""Browser journey from a new Vlog to an editable mixed timeline."""
import os
from pathlib import Path
import tempfile
import threading
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.parse import quote

from test_cut_delivery import media,P,ROOT
from playwright.sync_api import sync_playwright


def check_project_header(page, name, *, footage):
    header = page.locator("#projectDetail .ph").first
    heading = header.locator("h1")
    size = page.viewport_size
    try:
        for width in (1440, 1024, 768, 640, 390):
            page.set_viewport_size({"width": width, "height": 840})
            assert header.evaluate("""bar => {
                const controls = [...bar.querySelectorAll('button, select, h1')]
                const mid = el => el.getBoundingClientRect().y + el.offsetHeight / 2
                return controls.every(el => el.offsetWidth > 0 && Math.abs(mid(el)-mid(controls[0])) < 2)
                    && bar.scrollHeight <= bar.clientHeight + 1
                    && bar.scrollWidth <= bar.clientWidth + 1
            }"""), (name, width)
            pool = page.locator(".pool-card > header")
            assert pool.locator('button#openRaw[aria-label="打开项目文件夹"]').count() == 1
            if not footage:
                assert pool.locator("#openFootage + #tlImport").count() == 1
            assert pool.evaluate("""bar => {
                const items = [...bar.querySelectorAll('h3, button')]
                const mid = el => el.getBoundingClientRect().y + el.offsetHeight / 2
                return bar.scrollWidth <= bar.clientWidth + 1 &&
                    bar.querySelector('#openRaw').getBoundingClientRect().left >= items[0].getBoundingClientRect().right &&
                    items.every(el => el.offsetWidth > 0 && Math.abs(mid(el)-mid(items[0])) < 2)
            }"""), width
        assert heading.get_attribute("title") == name
        assert heading.get_attribute("aria-label") == name
        assert heading.inner_text() == name[:30] + "…"
        assert header.locator("#openFootage").count() == 0
    finally:
        page.set_viewport_size(size)


def check_pool(page):
    assert "点击预览，拖到轨道指派素材。" not in page.inner_text(".pool-card")
    zone = page.locator(".pool-card .pool-zone")
    assert zone.evaluate("""el => {
        const button = el.querySelector('.pool-add')
        const frame = el.getBoundingClientRect()
        const box = button.getBoundingClientRect()
        return getComputedStyle(el).borderStyle === 'dashed' &&
            button.textContent.trim() === '拖入+素材' && box.bottom <= frame.bottom &&
            frame.bottom - box.bottom < 12 && el.scrollWidth <= el.clientWidth + 1
    }""")
    with page.expect_file_chooser():
        zone.locator('.pool-add').click()
    pid = page.evaluate('state.pid')
    with page.expect_response(f"**/api/projects/{quote(pid)}/open") as opened:
        page.click('#openRaw')
    assert opened.value.request.method == 'POST'


def drop_image(page, name):
    zone = page.locator(".pool-zone")
    transfer = page.evaluate_handle("""async name => {
        const files = new DataTransfer()
        const blob = await new Promise(done => document.createElement('canvas').toBlob(done))
        files.items.add(new File([blob], name, {type:'image/png'}))
        return files
    }""", name)
    zone.dispatch_event("dragover", {"dataTransfer": transfer})
    assert zone.evaluate("el=>el.classList.contains('over')")
    zone.locator('.pool-add').dispatch_event("drop", {"dataTransfer": transfer})
    transfer.dispose()
    page.wait_for_selector(f'.pool-card .file:has-text("{name}")')
    assert not page.locator(".pool-zone.over").count()
    check_pool(page)


def check_new_project_panel(page):
    page.click('.top [data-tab="projects"]')
    page.click('#newProject')
    page.wait_for_selector('#np_mode [data-mode="talking"].on')
    panel = page.locator('#mbox')
    assert panel.locator('#np_mode .mode').count() == 5
    for width, height in ((1280, 720), (1024, 620), (768, 600), (590, 640), (390, 780)):
        page.set_viewport_size({"width": width, "height": height})
        assert panel.evaluate("""el => el.scrollWidth <= el.clientWidth + 1 &&
            el.scrollHeight <= el.clientHeight + 1""")
        if width >= 768:
            assert panel.evaluate("el => el.clientWidth > 680 && el.clientHeight <= 510")
            assert panel.locator('#np_mode .mode').evaluate_all(
                "buttons => buttons.every(b => b.offsetTop === buttons[0].offsetTop)")
        assert page.locator('#np_ok').evaluate("""el => {
            const r = el.getBoundingClientRect()
            return document.elementFromPoint(r.x + r.width/2, r.y + r.height/2) === el
        }""")
    page.set_viewport_size({"width": 1430, "height": 960})
    page.click('#np_mode [data-mode="screencast"]')
    assert panel.locator('#np_mode .mode.on').get_attribute('data-mode') == 'screencast'
    panel.get_by_role('button', name='取消').click()
    page.click('.top [data-tab="home"]')


@patch.dict(os.environ)
def test_editor():
    with tempfile.TemporaryDirectory() as temp:
        os.environ["ONEDRAFT_HOME"]=str(Path(temp)/"home")
        os.environ["ONEDRAFT_DATA_DIR"]=str(Path(temp)/"data")
        import server
        from capture import find_chrome
        class Local(ThreadingHTTPServer):
            request_queue_size=128
        class Files(server.H):
            def send_file(self,f):
                path=Path(f)
                for base in [server.ROOT,getattr(getattr(server,"OP",None),"DATA_ROOT",server.ROOT)]:
                    if path.is_relative_to(base/"projects"):
                        return super().send_file(folder/path.relative_to(base/"projects"))
                return super().send_file(path)
        folder=Path(temp)/"projects"
        folder.mkdir()
        with patch.object(P,"PROJECTS",folder),Local(("127.0.0.1",0),Files) as httpd,sync_playwright() as pw:
            thread=threading.Thread(target=httpd.serve_forever,daemon=True)
            thread.start()
            browser=pw.chromium.launch(executable_path=find_chrome())
            try:
                page=browser.new_page(viewport={"width":1430,"height":960})
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
                page.route("**/api/projects/*/open",lambda r:r.fulfill(json={"path":"raw"}))
                page.set_default_timeout(6000)
                page.goto(f"http://127.0.0.1:{httpd.server_port}/")
                page.wait_for_selector("#hmQuick")
                assert page.locator("#homeBody #hmFootage").count() == 1
                assert page.locator("#hmQuick > #hmAddQuick:first-child + #hmFootage").count() == 1
                assert page.locator("#hmQuick #hmDeep").count() == 0
                assert "深度拆解" not in page.inner_text("#hmQuick")
                check_new_project_panel(page)
                page.select_option("#hmType", "vlog")
                page.click("#hmFootage")
                page.wait_for_selector('#np_mode .mode.on[data-mode="footage"]')
                assert page.locator('#mbox').evaluate("el => el.clientHeight <= 510")
                assert page.input_value("#np_kind") == "vlog"
                vlog_name = '下雨的周末 "书店" & 咖啡馆的声音' * 5
                page.fill("#np_title", vlog_name)
                page.select_option("#np_kind","vlog")
                page.select_option("#np_aspect","16x9")
                page.click("#np_ok")
                page.wait_for_selector("#cutUpload")
                check_project_header(page, vlog_name, footage=True)
                assert page.locator(".tl-top > .pool-card #cutPick").count() == 1
                page.wait_for_selector("#odAgentLayer:not(.od-ag-hidden) #odAgInput")
                page.wait_for_function("document.querySelector('#odAgTitleText').textContent.includes('素材剪辑')")
                assert "导入" in page.inner_text("#cutGuide")
                check_pool(page)
                if os.environ.get("CUT_SCREEN"):
                    page.screenshot(path=os.environ["CUT_SCREEN"]+".empty.png")
                assert page.locator("#cutLocal").is_disabled()
                assert page.locator("#cutTarget").get_attribute("placeholder") == "不限"
                assert page.locator(".ps-pick #odKind").input_value() == "vlog"
                assert page.locator("#odPace option").count()==5
                assert page.locator(".ps-pick .pspk.on").count() == 1
                panels=[page.locator(s).bounding_box() for s in (".pool-card",".cut-monitor",".cut-side",".tl-card")]
                left,center,right,bottom = panels
                assert left["x"] < center["x"] < right["x"]
                assert all(abs(x["height"]-(960*.44+20))<1 for x in (left,center,right))
                assert bottom["y"] > center["y"] and bottom["width"] > center["width"]*2
                assert page.locator(".tl-stage .tl-ruler").count() == 1
                assert "本地粗剪" in page.inner_text(".cut-controls")
                assert "AI 粗剪" in page.inner_text(".cut-controls")
                pid=page.evaluate("state.pid")
                assert P.load(pid)["mode"]=="footage"
                sample=Path(temp)/"sample"
                sample.mkdir()
                media(sample)
                page.set_input_files("#cutPick",[str(sample/"a.mp4"),str(sample/"b.mp4")])
                page.wait_for_selector('[data-asset="1"]')
                check_pool(page)
                page.fill("#cutBrief","下雨")
                page.locator("#cutAssets input").first.uncheck()
                page.locator("#cutAssets input").first.check()
                page.click('[data-panel="pack"]')
                page.select_option("#odPace","music")
                page.wait_for_function("document.querySelector('#odPace option[selected]')?.value==='music'")
                page.click(".ps-pick .pspk[data-pk='od-tutorial']")
                page.wait_for_selector(".ps-pick .pspk.on[data-pk='od-tutorial']")
                page.click('[data-panel="rough"]')
                assert page.input_value("#cutBrief") == "下雨"
                page.click("#cutScan")
                page.wait_for_selector("[data-shot]")
                assert page.input_value("#cutBrief")=="下雨"
                assert page.locator(".pool-card .files .file").count() == 2
                assert page.locator(".flow #cutLocal").count() == 1
                assert page.locator("#cutLocal").is_enabled()
                assert "画面" in page.inner_text("#cutVision")
                page.fill("#cutTarget","-2")
                page.click("#cutLocal")
                assert page.locator("#cutTarget:invalid").count() == 1
                page.fill("#cutTarget","")
                if os.environ.get("CUT_SCREEN"):
                    page.screenshot(path=os.environ["CUT_SCREEN"]+".ready.png")
                page.click("#cutLocal")
                page.click("#cutAccept")
                page.wait_for_selector('[data-version="1"]')
                assert page.locator("[data-video]").count()==2
                lane = page.locator(".tl-lane:has([data-video])")
                lane.evaluate("el => el.scrollIntoView({block:'center',behavior:'instant'})")
                box = lane.bounding_box()
                page.mouse.move(box["x"] + 15, box["y"] + 2)
                page.mouse.down()
                page.mouse.move(box["x"] + box["width"] - 15, box["y"] + 30, steps=6)
                page.mouse.up()
                assert page.locator(".cut-row input:checked").count() == 2
                assert page.locator("[data-video].msel").count() == 2
                page.keyboard.press("Escape")
                assert not page.locator(".cut-row input:checked").count()
                page.click('[data-video="0"]', modifiers=["Meta"])
                page.click('[data-video="1"]', modifiers=["Shift"])
                assert page.locator(".cut-row input:checked").count() == 2
                page.wait_for_function("document.querySelector('#odAgCapCtx').textContent.includes('2 个片段')")
                page.click('[data-panel="pack"]')
                page.click(".ps-pick .pspk[data-pk='od-vlog']")
                page.wait_for_selector(".ps-pick .pspk.on[data-pk='od-vlog']")
                assert page.locator("[data-video].msel").count() == 2
                page.click('[data-video="0"]', modifiers=["Meta"])
                assert page.locator(".cut-row input:checked").count() == 1
                page.keyboard.press("Escape")
                assert not page.locator(".cut-row input:checked").count()
                page.click('[data-video="0"]')
                assert page.locator(".cut-side #cutOut").is_visible()
                page.fill("#cutOut","")
                page.click("#cutSave")
                page.wait_for_selector("#cutOut[aria-invalid=true]")
                assert "终点" in page.inner_text("#cutError")
                page.fill("#cutOut","2")
                page.check('[value="order"]')
                page.click("#cutSave")
                page.wait_for_selector('[data-version="2"]')
                page.click("#cutUndo")
                page.wait_for_selector('[data-version="3"]')
                page.click("#cutRedo")
                page.wait_for_selector('[data-version="4"]')
                page.click("#cutPreview")
                page.wait_for_selector("#cutPlayer")
                page.wait_for_function("document.querySelector('#cutPlayer').readyState>=1 && document.querySelector('[data-shot] img').naturalWidth>0")
                player = page.query_selector("#cutPlayer")
                page.click('[data-tl-zoom="in"]')
                assert player.evaluate("el => el.isConnected")
                assert "150%" in page.inner_text(".tl-zoom")
                page.click('[data-tl-zoom="fit"]')
                ruler = page.locator(".tl-ruler-track")
                ruler.click()
                page.wait_for_function("document.querySelector('#cutPlayer').currentTime > 0")
                assert page.locator('.tl-playhead').evaluate("el => Math.abs(parseFloat(el.style.left)-50) < 2")
                # Never send a model request or create a draft in this test.
                sent=[]
                def block(route):
                    sent.append(route.request.post_data_json)
                    route.fulfill(json={"error":"test only"})
                page.click('[data-panel="rough"]')
                page.click('#cutDeselect')
                assert page.locator("#cutStory").is_disabled()
                page.click('[data-video="1"]', modifiers=["Meta"])
                page.route("**/assembly",block)
                for key in ("Vision","Story","Arrange","Push"):
                    page.click("#cut"+key)
                    panel=page.locator("#odDialog[open]")
                    panel.wait_for()
                    box=panel.bounding_box()
                    assert abs(box["x"]+box["width"]/2-715)<2
                    assert abs(box["y"]+box["height"]/2-480)<2
                    if key!="Push":
                        assert "费用" in panel.inner_text()
                    page.click("#odCancel")
                assert not sent
                page.click("#cutStory")
                with page.expect_request("**/assembly"):
                    page.click("#odAccept")
                assert len(sent)==1 and sent[0]["act"]=="story" and sent[0]["confirmed"]
                page.unroute("**/assembly")
                page.click('[data-video="1"]', modifiers=["Meta"])
                page.locator("#cutSound").locator("..").hover()
                page.click("#cutSound")
                page.fill("#cutOut","1")
                page.click("#cutSave")
                page.wait_for_selector('[data-version="5"]')
                assert page.locator("[data-sound]").count()>=1
                for off in [True, False]:
                    page.click(".tl-row:has(#cutSound) .tl-sw")
                    page.wait_for_selector('.tl-row:has([data-sound]) .tl-sw input' + (':disabled' if off else ':enabled'),state="attached")
                page.click('.tl-row:has(#cutMotion) .tl-lane',position={"x":20,"y":20})
                assert page.locator('.tl-card + .tr-dock #trForm').is_visible()
                assert not page.is_visible('#modal')
                page.select_option("#trLayout","lesson-board")
                page.click("#trEventAdd")
                page.fill('[name=offset]',".3")
                page.click("#cutSave")
                page.wait_for_selector('[data-version="6"]')
                from urllib.parse import quote
                page.goto(f"http://127.0.0.1:{httpd.server_port}/?project={quote(pid)}")
                page.wait_for_selector('[data-version="6"]')
                assert page.locator("[data-motion]").count()==1
                lanes = page.locator(".tl-stage .tl-row")
                assert lanes.count() >= 4
                viewport = page.viewport_size
                page.set_viewport_size({"width": 960, "height": 640})
                page.click('[data-tl-zoom="in"]')
                assert page.locator("#cutDesk .tl-stage .tl").evaluate("""el => {
                    const card = el.closest('.tl-card')
                    el.scrollLeft = 90
                    return el.scrollLeft > 0 && el.scrollHeight <= el.clientHeight + 1
                        && card.scrollHeight <= card.clientHeight + 1
                }""")
                page.click('[data-tl-zoom="fit"]')
                page.set_viewport_size(viewport)
                assert lanes.locator(".tl-lab .tl-ico svg").count() == lanes.count()
                assert lanes.locator(".tl-lab [data-tl-layer]").count() == lanes.count()
                page.mouse.move(1,1)
                assert not lanes.locator(".tl-lab button:visible").count()
                for off in [True, False]:
                    with page.expect_response("**/assembly") as response:
                        page.click('.tl-row:has([data-motion]) .tl-sw')
                    assert response.value.ok
                    page.wait_for_selector('.tl-row:has([data-motion])' + ('.tl-layer-off' if off else ':not(.tl-layer-off)'))
                    assert page.locator("[data-motion]").count() == 1
                assert page.locator(".cut-row input[type=checkbox]").count() == 2
                assert not page.locator("#cutPlayer").count()
                if os.environ.get("CUT_SCREEN"):
                    page.screenshot(path=os.environ["CUT_SCREEN"])
                import ai
                selected=P.jload(folder/pid/"assembly.json")["plan"]["clips"][0]["id"]
                with patch.object(ai,"chat_json_msgs",return_value={"reply":"建议添加画面文字",
                        "edits":[{"id":selected,"caption":"雨中的书店"}]}) as model:
                    page.click('[data-video="0"]',modifiers=["Meta"])
                    page.fill("#odAgInput","为这段加画面文字")
                    page.click("#odAgSend")
                    page.wait_for_selector("#odAgBody [data-ag-apply]")
                    assert model.call_count==1
                    page.click("#odAgBody [data-ag-apply]")
                    page.wait_for_selector("#cutAccept")
                    assert "雨中的书店" in page.inner_text("#mbox")
                    assert page.locator("#cutDesk").get_attribute("data-version")=="6"
                    page.click("#cutAccept")
                    page.wait_for_selector('[data-version="7"]')
                    page.click("#cutUndo")
                    page.wait_for_selector('[data-version="8"]')
                    page.click("#odAgToggle")
                    page.click("#odAgClear")
                    page.wait_for_selector("#odAgBody .od-ag-empty")
                    page.click("#odAgToggle")
                page.click("#cutWhole")
                page.wait_for_selector('[data-version="9"]')
                assert page.locator("[data-video]").count()==3
                with page.expect_response("**/assembly") as rejected:
                    page.drag_and_drop('[data-asset="1"]','.cut-lane .tl-lane',target_position={"x":10,"y":10})
                assert "锁定" in rejected.value.json()["error"]
                assert page.locator("[data-video]").count()==3
                with page.expect_response("**/assembly") as accepted:
                    page.drag_and_drop('[data-asset="1"]','[data-video="2"]',target_position={"x":12,"y":10})
                assert accepted.value.ok,accepted.value.json()
                page.wait_for_selector('[data-version="10"]')
                assert "b.mp4" in page.inner_text('[data-video="2"]')
                page.click("[data-insert='0']")
                page.wait_for_selector('[data-version="11"]')
                assert page.locator("[data-video]").count()==5
                long_name = "OneDraftRecordingWithoutSpaces" * 5
                other = P.create(long_name, mode="talking")
                P.jsave(folder / other / "script.json", {"lines": [{"id": "L1", "text": "示例原稿"}]})
                P.save(other, {**P.load(other), "script": "script.json"})
                page.evaluate("pid=>openProject(pid)",other)
                page.wait_for_selector("#openFootage")
                check_project_header(page, long_name, footage=False)
                check_pool(page)
                drop_image(page, 'script-drop.png')
                page.click("#openFootage")
                page.wait_for_selector("#cutBack")
                page.wait_for_selector("#cutScript")
                check_project_header(page, long_name, footage=True)
                drop_image(page, 'footage-drop.png')
                assert page.locator(".tl-top .ps-pick #odKind").count() == 1
                page.wait_for_function("document.querySelector('#odAgTitleText').textContent.includes('素材剪辑')")
                page.click("#cutBack")
                page.wait_for_selector("#openFootage")
                page.wait_for_function("document.querySelector('#odAgTitleText').textContent.includes('导演 Agent')")
                assert P.load(other)["title"] == long_name
                assert P.load(other)["mode"]=="talking" and not (folder/other/"assembly.json").exists()
                assert not errors,errors
            finally:
                browser.close()
                httpd.shutdown()
                thread.join()


if __name__=="__main__":
    test_editor()
