"""Run from the repository root with the OneDraft Python environment."""
import os
import json
from unittest.mock import patch
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check_track_headers(page):
    page.mouse.move(1,1)
    labels = page.locator(".tl-row > .tl-lab")
    assert labels.count() >= 8
    assert not labels.locator("input[type=checkbox]:not([data-tl-layer])").count()
    assert labels.locator("[data-tl-layer]").count() == labels.count()
    assert labels.locator("[data-tr-add]:visible").count() == 0
    assert labels.evaluate_all("""labels => {
        const icons = labels.map(el => el.querySelector('.tl-ico svg')?.getBoundingClientRect())
        const names = labels.map(el => el.querySelector('.tl-lab-name > span'))
        return icons.every(r => r && r.width === 14 && r.height === 14 && r.left === icons[0].left)
            && names.every(n => n && n.scrollWidth <= n.clientWidth
                && n.getBoundingClientRect().left === names[0].getBoundingClientRect().left)
    }""")


def check_full_height(page):
    assert page.locator(".script-studio .tl-stage .tl").evaluate("""el => {
        const card = el.closest('.tl-card')
        const rows = el.querySelectorAll('.tl-row')
        return rows.length > 0 && el.scrollHeight <= el.clientHeight + 1
            && card.scrollHeight <= card.clientHeight + 1
            && rows[rows.length - 1].getBoundingClientRect().bottom <= el.getBoundingClientRect().bottom + 1
    }""")


def check_keyword_fields(page):
    page.click('.tl-kw[data-kw-id="L1"]')
    page.wait_for_selector('#tlInsp #kwHuazi')
    for width in (1440, 960, 768, 390):
        page.set_viewport_size({"width":width,"height":960})
        assert page.locator("#tlInsp").evaluate("""panel => {
            const fields = [...panel.querySelectorAll('.tl-kw-field select')]
            const labels = [...panel.querySelectorAll('.tl-kw-field span')]
            const rect = el => el.getBoundingClientRect()
            const title = panel.querySelector(".tl-insp-h b")
            const actions = panel.querySelector(".tl-insp-nav")
            const count = panel.querySelector(".tl-insp-req .tl-insp-idx")
            const text = panel.querySelector(".tl-insp-req .tl-spoken-text")
            const mid = el => rect(el).top + rect(el).height/2
            return count && text && Math.abs(mid(title)-mid(actions))<2 &&
                rect(actions).left>=rect(title).right && rect(count).left>=rect(text).right &&
                Math.abs(mid(count)-mid(text))<2 &&
                fields.length===4 && panel.scrollWidth<=panel.clientWidth+1 &&
                fields.every(s=>rect(s).width===rect(fields[0]).width && rect(s).x===rect(fields[0]).x) &&
                labels.every(l=>rect(l).height < 24) &&
                rect(panel.querySelector('[data-lfx="save"]')).top >= rect(fields[3]).bottom
        }"""), width
    page.set_viewport_size({"width":1440,"height":960})
    if os.environ.get("KEYWORD_SCREENSHOT"):
        page.select_option("#kwHuazi", "")
        page.locator(".script-studio .cut-side").screenshot(path=os.environ["KEYWORD_SCREENSHOT"])
    page.click('[data-tl-nav="next"]')
    page.wait_for_selector('#tlInsp .tl-spoken-text:has-text("看语境")')
    assert page.inner_text('#tlInsp .tl-insp-idx') == "2/2"
    page.click('[data-tl-nav="prev"]')
    page.wait_for_selector('#tlInsp .tl-spoken-text:has-text("找原句")')
    page.click('[data-script-panel="pack"]')


def check_motion_dialog(page):
    for width, height in ((1440, 900), (1024, 720), (768, 700), (390, 640)):
        page.set_viewport_size({"width":width, "height":height})
        assert page.locator("#mbox").evaluate("""box => {
            const rect = s => box.querySelector(s).getBoundingClientRect()
            const bounds = box.getBoundingClientRect()
            const left = rect("#trStart"), right = rect("#trEasy")
            return (innerWidth < 960 || (bounds.width>=Math.min(1050,innerWidth*.88)
                && left.right < right.left && Math.abs(left.top-right.top)<60)) &&
                rect("footer").bottom<=innerHeight && rect("header").top>=0 &&
                rect("#trSave").bottom<=bounds.bottom && box.scrollHeight<=box.clientHeight+1 &&
                [...box.querySelectorAll("form, section, .tr-grid, .tr-event")].every(
                    el=>el.scrollWidth<=el.clientWidth+1)
        }"""), (width, height)
    page.set_viewport_size({"width":1440,"height":960})
    if os.environ.get("MOTION_SCREENSHOT"):
        page.wait_for_selector("#toast",state="hidden")
        page.locator("#mbox").screenshot(path=os.environ["MOTION_SCREENSHOT"])


def check_project_workspace(page):
    studio = page.locator(".script-studio")
    assert studio.count() == 1
    assert page.locator(".script-studio .flow, .script-studio .ps-row").count() == 0
    assert page.locator(".script-studio ~ .flow #runAll, .script-studio ~ .ps-row").count() == 2
    for width in (1440, 960, 768):
        page.set_viewport_size({"width": width, "height": 940})
        pool, monitor, side, timeline = [
            studio.locator(sel).bounding_box() for sel in (".pool-card", ".cut-monitor", ".cut-side", ".tl-card")
        ]
        assert abs(pool["y"] - monitor["y"]) < 1
        if width >= 960:
            assert abs(side["y"] - monitor["y"]) < 1
            assert pool["x"] < monitor["x"] < side["x"]
        assert timeline["y"] >= side["y"] + side["height"]
        assert timeline["width"] >= pool["width"] + monitor["width"]
        assert studio.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        check_full_height(page)
    page.set_viewport_size({"width": 1440, "height": 960})
    assert page.is_visible(".cut-side #odKind")
    assert page.locator(".script-studio .od-pick > .pspks .pspk[data-pk^='od-'] b").evaluate_all(
        "items => items.length > 0 && items.every(n => n.scrollWidth <= n.clientWidth + 1)")
    page.click('[data-tl-zoom="in"]')
    page.click('[data-tl-zoom="in"]')
    check_full_height(page)
    assert page.locator(".script-studio .tl-stage .tl").evaluate("""el => {
        const label = el.querySelector('.tl-row .tl-lab')
        const x = label.getBoundingClientRect().left
        el.scrollLeft = 110
        return el.scrollLeft > 0 && Math.abs(label.getBoundingClientRect().left - x) <= 1
    }""")
    page.click('[data-tl-zoom="fit"]')
    assert page.is_disabled("#tlFinalMode")
    with page.expect_file_chooser():
        page.click("#tlImport")
    page.click('#drop [data-df="book.png"]')
    assert page.is_visible("#tlPreviewImage")
    page.click('#drop [data-df="demo.mp4"]')
    assert page.locator("#tlPreviewVideo").get_attribute("src").endswith("/raw/demo.mp4")
    page.click('#tlPvExpand')
    assert page.locator("#tlPvBig").get_attribute("src").endswith("/raw/demo.mp4")
    page.click('#tlPvClose')
    page.click('.tl-script [data-line="L2"]')
    page.wait_for_selector(".cut-side #tlInsp .tl-insp-h")
    assert "L2" in page.inner_text("#tlInsp")
    assert page.locator("#tlInsp").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    assert page.inner_text("#tlCurTime") == "00:03"
    page.click('[data-script-panel="pack"]')
    assert page.is_visible("#odKind") and not page.is_visible("#tlInsp")


def check_monitor(page, url):
    def with_preview(route):
        data = route.fetch().json()
        data["artifacts"]["preview"] = "/files/projects/shot-test/work/preview.mp4"
        data["status"]["tracks_dirty"] = True
        route.fulfill(json=data)

    page.route("**/api/projects/shot-test", with_preview)
    page.evaluate("async()=>{LAST='';await renderProject()}")
    page.wait_for_function("document.querySelector('#tlPreviewVideo').readyState >= 2")
    assert page.locator('#tlFinalMode').get_attribute('aria-pressed') == "true"
    assert "旧预览" in page.inner_text("#tlPlaying")
    page.click('#drop [data-df="demo.mp4"]')
    page.wait_for_function("document.querySelector('#tlPreviewVideo').readyState >= 2")
    assert page.locator('#tlRawMode').get_attribute('aria-pressed') == "true"
    page.eval_on_selector('#tlPreviewVideo', 'el => el.currentTime = 1.2')
    page.wait_for_function("document.querySelector('#tlMediaTime').textContent.startsWith('00:01')")
    assert page.inner_text("#tlCurTime") == "00:03"
    assert not page.request.get(url+'/api/projects/shot-test').json()['project'].get('aroll')
    page.click('#tlFinalMode')
    page.wait_for_function("document.querySelector('#tlPreviewVideo').currentTime >= 2.99")
    page.click('#tlRawMode')
    page.click('.tl-script [data-line="L1"]')
    page.wait_for_selector('#tlInsp .tl-insp-h:has-text("L1")')
    assert page.locator('#tlFinalMode').get_attribute('aria-pressed') == "true"
    assert page.inner_text("#tlCurTime") == "00:00"
    page.unroute("**/api/projects/shot-test")
    page.evaluate("async()=>{LAST='';await renderProject()}")


def check_marquee(page):
    lane = page.locator(".tl-script .tl-lane")
    lane.evaluate("el => el.scrollIntoView({block:'center', behavior:'instant'})")
    box = lane.bounding_box()
    page.mouse.move(box["x"] + 12, box["y"] + 2)
    page.mouse.down()
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + 40, steps=6)
    page.mouse.up()
    assert page.locator(".tl-script .msel").count() == 2
    assert page.is_visible(".cut-side .tl-batch-bar")
    assert "轨道框" not in page.inner_text(".tl-batch-bar")
    page.keyboard.press("Escape")
    assert page.locator(".tl-script .msel").count() == 0
    page.click(".tl-script .tl-lab-name")
    assert not page.locator(".tl-script .msel").count()
    page.click('.tl-script [data-line="L1"]', modifiers=["Meta"])
    page.click('.tl-script [data-line="L3"]', modifiers=["Shift"])
    assert page.locator(".tl-script .msel").count() == 3
    page.keyboard.press("Escape")
    page.click(".tl-script .tl-sw")
    assert page.locator(".tl-script.tl-layer-off").count() == 1
    page.click(".tl-script .tl-sw")
    assert not page.locator(".tl-script.tl-layer-off").count()


def check_delayed_library_response(page):
    # 模拟旧请求在用户切换到整片包装并开始预览后才完成。
    assert page.evaluate("""async () => {
        const originalFetch = window.fetch
        let release
        const wait = new Promise(resolve => { release = resolve })
        const stale = {...LIB, staleResponse: true}
        window.fetch = (url, options) => url === '/api/library' ? wait : originalFetch(url, options)
        const pending = renderLib()
        window.fetch = originalFetch
        await renderLib()
        const card = document.querySelector('#libBody .od-pack-play')
        card.click()
        release(new Response(JSON.stringify(stale)))
        await pending
        const playing = card.isConnected && card.dataset.playback === 'playing'
        PackagePreview.stop()
        return playing && !LIB.staleResponse
    }"""), "较早的素材库响应打断了正在播放的包装"


def check_package_previews(page, cards):
    controls = cards.locator(".od-scene .od-pack-play")
    assert controls.count() == 20
    assert not cards.locator('[data-playback="playing"]').count()
    for button in controls.all():
        button.click()
        assert button.get_attribute("data-playback") == "playing"
        assert cards.locator('[data-playback="playing"]').count() == 1
        assert not button.locator(".od-pack-state").evaluate("el => el.getAnimations({subtree:true}).length")
        assert button.evaluate("""button => {
            const animations = button.parentElement.getAnimations({subtree:true})
            return animations.filter(a => a.effect.target !== button && !button.contains(a.effect.target)).length >= 3
        }""")
    last = controls.last
    last.evaluate("b => b.parentElement.querySelector('small').getAnimations()[0].finish()")
    last.press("Space")
    assert last.get_attribute("data-playback") == "paused"
    assert last.evaluate("""b=>b.parentElement.getAnimations({subtree:true})
                         .every(a=>['finished','paused'].includes(a.playState))""")
    last.press("Enter")
    assert last.get_attribute("data-playback") == "playing"
    assert last.evaluate("b => b.parentElement.querySelector('small').getAnimations()[0].playState === 'finished'")
    last.evaluate("b => b.parentElement.getAnimations({subtree:true}).forEach(a=>a.finish())")
    page.wait_for_selector('.od-scene.od-typewriter [data-playback="idle"]')
    last.click()
    assert last.get_attribute("data-playback") == "playing"
    assert not page.locator("#saveBar").is_visible()
    assert not page.locator(".od-packages > details, .od-packages [data-pack=none]").count()
    assert "旧版兼容" not in page.locator(".od-packages").inner_text()
    controls.first.click()
    assert last.get_attribute("data-playback") == "idle"
    page.evaluate("PackagePreview.stop()")


def check_package_management(page, url):
    header = page.locator(".od-pack-head")
    tabs = header.get_by_role("tab")
    assert tabs.all_text_contents() == ["预置包装", "我的包装"]
    assert "点击封面播放" not in header.inner_text()
    assert not page.locator(".od-packages h4").count()
    builtin, mine = tabs.first, tabs.last
    assert builtin.get_attribute("aria-selected") == "true"
    page.locator(".od-main-packs .od-pack-play").first.click()
    mine.click()
    assert mine.get_attribute("aria-selected") == "true"
    assert not page.is_visible(".od-main-packs")
    assert not page.locator('.od-packages [data-playback="playing"]').count()
    assert page.get_by_role("tabpanel", name="我的包装").is_visible()
    assert page.is_visible("#pkUploadBtn")
    mine.press("ArrowLeft")
    assert page.get_by_role("tabpanel", name="预置包装").is_visible()
    assert builtin.evaluate("el=>document.activeElement===el")
    assert page.locator(".od-main-packs .od-feature:visible").count() == 20
    with page.expect_download() as download:
        page.locator('#libBody [href="/api/packaging/template-sample"]').click()
    sample = json.loads(download.value.path().read_text())
    assert "素材库 → 整片包装" in sample["_说明"]
    fixture = {**sample, "id": "od-ui-test", "name": "试播包装", "custom": True}
    library = page.request.get(url + '/api/library').json()
    # Exercise the UI without touching installed presets or the local trash.
    page.route('**/api/library', lambda r: r.fulfill(json={
        **library, "packaging": [*library["packaging"], fixture]}))
    page.route('**/api/packaging/upload', lambda r: r.fulfill(json=fixture))
    page.route('**/api/packaging/delete', lambda r: r.fulfill(json={"ok": True}))
    page.click("#pkUploadBtn")
    page.fill("#pkJson", json.dumps(fixture))
    with page.expect_request("**/api/packaging/upload") as upload:
        page.click("#pkOk")
    assert json.loads(upload.value.post_data_json["raw_json"])["id"] == fixture["id"]
    page.click('.pkdemo [data-pack="od-ui-test"]')
    assert page.is_visible('.pkdemo [data-playback="playing"]')
    assert mine.get_attribute("aria-selected") == "true"
    assert not page.is_visible(".od-main-packs")
    builtin.click()
    assert not page.is_visible('[data-del-pk="od-ui-test"]')
    assert not page.locator('.od-packages [data-playback="playing"]').count()
    mine.click()
    page.unroute('**/api/library')
    page.click('[data-del-pk="od-ui-test"]')
    with page.expect_request("**/api/packaging/delete") as deletion:
        page.click("#odAccept")
    assert deletion.value.post_data_json == {"id": fixture["id"]}
    page.wait_for_selector('[data-del-pk="od-ui-test"]', state="detached")
    assert page.is_visible("#libBody .od-packages")
    assert mine.get_attribute("aria-selected") == "true"
    assert not page.is_visible(".od-main-packs")
    if not any(pack.get("custom") for pack in library["packaging"]):
        assert page.get_by_text("暂无自定义包装", exact=True).is_visible()
    builtin.click()
    page.click('.od-main-packs .od-vlog .od-pack-play')
    page.click('#libNav [data-sub="bgcards"]')
    page.wait_for_selector('.od-packages', state="detached")
    page.click('#libNav [data-sub="packaging"]')
    page.wait_for_selector('.od-main-packs')
    assert not page.locator('.od-packages [data-playback="playing"]').count()


def exercise(page, url):
    errors = []
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.set_default_timeout(5000)
    page.route("**/api/update/check*",lambda r:r.fulfill(json={}))
    page.route("**/api/projects",lambda r:r.fulfill(json=[]))
    page.add_init_script("""localStorage.setItem('od-ui', JSON.stringify({tab:'library',sub:'layouts'}));""")
    page.goto(url)
    page.evaluate("()=>showTab('library')")
    page.select_option("#libCapability","reveal")
    expected=sum("reveal" in l["capabilities"]["events"] for l in json.loads((ROOT/"motion/catalog/layouts.json").read_text())["layouts"])
    assert page.locator(".lcard").count()==expected
    page.select_option("#libCapability","resume")
    assert page.locator('.lcard[data-name="lesson-board"]').count()==1
    assert page.locator('.lcard[data-name="numbered-list"]').count()==1
    assert page.locator('.lcard[data-name="screen-annotate"]').count()==0
    page.select_option("#libCapability","")
    assert page.locator('#libCapability option[value="spotlight"]').count()==0
    assert page.locator('.lcard[data-name="screen-annotate"],.lcard[data-name="vertical-frame"]').count()==0
    assert page.locator(".lcard").count()==page.evaluate("LIB.layouts.filter(l=>l.previewable).length")
    assert str(page.locator(".lcard").count()) in page.inner_text("#libIntentSel option:first-child")
    page.evaluate("async()=>{showTab('projects');await openProject('shot-test')}")
    page.wait_for_selector('[data-tr-lane="motion_shots"]')
    check_track_headers(page)
    check_project_workspace(page)
    check_monitor(page, url)
    check_keyword_fields(page)
    check_marquee(page)
    assert page.locator('#trLegacy,.tr-bar,#tlFxLane').count()==0
    assert page.locator('.tl-card [data-od]').count()==1
    assert page.locator('.tl-card h3 [data-od="audit"]').inner_text()=="审片"
    assert page.locator('.flow details [data-od="usage"]').count()==1
    assert page.locator('.ps-card-head [data-od="preferences"]').count()==int(page.evaluate('!!LIB.private_preferences'))
    assert not page.locator('.tl-inner #trAiPick,.tl-inner #trBuild').count()
    page.click('[data-od="audit"]')
    page.wait_for_selector('.od-reader [data-od="review"]')
    assert page.is_disabled('.od-reader [data-od="frames"]')
    assert "S_L1" in page.inner_text('.od-reader')
    page.click('#odClose')
    assert not page.request.get(url+'/api/projects/shot-test').json()['tracks']['active']
    def save():
        page.click("#trSave")
        page.wait_for_function("()=>!document.querySelector('#trSave') || !!document.querySelector('#trError')?.textContent")
        if page.locator("#trError").count():
            raise AssertionError(page.locator("#trError").inner_text())
    before = page.request.get(url+'/api/projects/shot-test').json()
    for off in [True, False]:
        with page.expect_response("**/tracks") as response:
            page.click('[data-tr-lane="materials"] .tl-sw')
        assert response.value.ok
        page.wait_for_selector('[data-tr-lane="materials"]' + ('.tl-layer-off' if off else ':not(.tl-layer-off)'))
        updated = page.request.get(url+'/api/projects/shot-test').json()
        assert ("materials" in updated["project"].get("track_mutes", [])) == off
        assert updated["script"] == before["script"] and not updated["tracks"]["active"]
    page.click('[data-tr-lane="materials"] .tl-lane', position={"x":12,"y":20})
    page.select_option("#trSource","book.png")
    page.select_option("#trEnd","L3")
    save()
    page.wait_for_selector('.pool-card #trAiPick')
    assert page.locator('.tl-card h3 #trBuild').count()==1
    assert not page.is_checked('#trAiPick')
    page.route('**/api/ai/config',lambda r:r.fulfill(json={"routes":{"asset_pick":{"provider":"sample","issue":""}}}))
    page.route('**/api/media/config',lambda r:r.fulfill(json={"ai_pick":True}))
    page.click('#trAiPick')
    page.click('#odCancel')
    page.wait_for_function("()=>!document.querySelector('#trAiPick').disabled")
    assert not page.is_checked('#trAiPick')
    page.click('#trAiPick')
    with page.expect_response("**/shot-test/update") as updated:
        page.click('#odAccept')
    assert updated.value.request.post_data_json=={"track_ai_pick":True}
    page.wait_for_selector('.pool-card #trAiPick:checked:enabled')
    page.unroute('**/api/ai/config')
    page.unroute('**/api/media/config')
    page.route("**/shot-test/run",lambda r:r.fulfill(json={"ok":True}))
    with page.expect_request("**/shot-test/run") as preview:
        page.click("#trBuild")
    assert preview.value.post_data_json["stages"]==["align","layouts","broll","timeline","preview"]
    page.click('[data-clipid="S_L1"]')
    assert page.locator(".tr-event").count()==3
    page.select_option("#trMode","inset")
    page.select_option("#trTarget",index=2)
    save()
    page.locator('[data-tr-add="aroll_shots"]').first.locator('..').hover()
    page.click('[data-tr-add="aroll_shots"]')
    page.select_option("#trMode","pip")
    page.select_option("#trEnd","L2")
    save()
    page.locator('[data-tr-add="screen_shots"]').first.locator('..').hover()
    page.click('[data-tr-add="screen_shots"]')
    page.select_option("#trSource","demo.mp4")
    page.select_option("#trEnd","L3")
    save()
    page.click('[data-tr-lane="screen_shots"] [data-clipid]')
    page.click("#trDelete")
    page.click("#odAccept")
    page.wait_for_selector('[data-tr-lane="screen_shots"] [data-clipid]',state="detached")
    page.locator('[data-tr-lane="motion_shots"] .tl-lab-name').first.click(button="right")
    assert page.input_value("#trLayer") == "2"
    page.select_option("#trLayout","screen-annotate")
    page.select_option("#trEnd","L2")
    page.click("#trEventAdd")
    save()
    assert page.locator("[data-clipid]").count()==4
    clip=page.locator('[data-tr-lane="aroll_shots"] [data-clipid]')
    clip.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
    bounds=clip.bounding_box()
    y=bounds["y"]+10
    with page.expect_response("**/tracks") as response:
        page.mouse.move(bounds["x"]+18,y)
        page.mouse.down()
        page.mouse.move(bounds["x"]+18+bounds["width"]*.55,y,steps=14)
        page.mouse.up()
    assert response.value.ok,response.value.text()
    page.wait_for_function("""()=>document.querySelector('[data-tr-lane="aroll_shots"] [data-clipid] span')?.textContent.includes("小窗")""")
    assert response.value.json()["tracks"]["aroll_shots"][0]["from"]=="L2"
    page.wait_for_selector('[data-tr-lane="aroll_shots"] [title*="L2–L3"]')
    bounds=clip.bounding_box()
    with page.expect_response("**/tracks") as response:
        page.mouse.move(bounds["x"]+2,y)
        page.mouse.down()
        page.mouse.move(bounds["x"]-80,y,steps=10)
        page.mouse.up()
    assert response.value.json()["tracks"]["aroll_shots"][0]["from"]=="L1"
    page.wait_for_selector('[data-tr-lane="aroll_shots"] [title*="L1–L3"]')
    page.click('[data-clipid="S_L1"]')
    assert page.locator('#trTarget').input_value().startswith('M')
    assert page.locator('#trEasy input').count()>=4
    page.locator('#trEasy input').first.fill("本周阅读")
    assert json.loads(page.locator('#trData').input_value())["title"]=="本周阅读"
    page.click('#trClose')

    page.locator('[data-tr-add="motion_shots"]').first.locator('..').hover()
    page.click('[data-tr-add="motion_shots"]')
    page.select_option("#trLayout","lesson-board")
    page.select_option("#trMode","inset")
    page.select_option("#trLayer","3")
    page.select_option("#trStart","L1")
    page.select_option("#trEnd","L1")
    page.click("#trEventAdd")
    save()
    initial = page.request.get(url+'/api/projects/shot-test').json()["tracks"]
    root = next(c for c in initial["motion_shots"] if c["layout"]=="lesson-board")
    page.wait_for_selector('[data-depth="3"] [data-tr-add="motion_shots"]',state="attached")
    check_track_headers(page)
    page.locator('[data-depth="3"] [data-tr-add="motion_shots"]').first.locator('..').hover()
    page.click('[data-depth="3"] [data-tr-add="motion_shots"]')
    page.select_option("#trStart","L3")
    page.select_option("#trResume", root["id"])
    assert page.locator("#trLayout").input_value()=="lesson-board"
    assert page.is_disabled("#trLayout") and not page.is_visible("#trEasy")
    page.select_option("#trMode","overlay")
    assert page.is_visible("#trCorner")
    page.click("#trEventAdd")
    assert page.locator('[name=index]').input_value()=="2"
    assert page.locator('[name=action]').input_value()=="reveal"
    page.select_option("#trCorner","tr")
    page.dispatch_event("#trStart","change")
    assert page.locator("#trCorner").input_value()=="tr"
    page.select_option("#trCorner","tl")
    save()
    updated=page.request.get(url+'/api/projects/shot-test').json()["tracks"]
    tail=next(c for c in updated["motion_shots"] if c.get("resume")==root["id"])
    assert "data" not in tail and tail["corner"]=="tl"
    page.click('[data-clipid="'+tail["id"]+'"]')
    assert page.locator("#trResume").input_value()==root["id"]
    page.select_option("#trResume","")
    assert not page.is_disabled("#trLayout") and page.is_visible("#trEasy")
    page.click("#trClose")
    page.click('[data-clipid="'+tail["id"]+'"]')
    page.click("#trDelete")
    page.click("#odAccept")
    page.wait_for_selector('[data-clipid="'+tail["id"]+'"]', state="detached")
    page.click('[data-clipid="'+root["id"]+'"]')
    check_motion_dialog(page)
    page.select_option('[name=action]','focus')
    save()
    page.wait_for_selector('[data-depth="3"] [data-tr-add="motion_shots"]',state="attached")
    check_track_headers(page)
    page.locator('[data-depth="3"] [data-tr-add="motion_shots"]').first.locator('..').hover()
    page.click('[data-depth="3"] [data-tr-add="motion_shots"]')
    page.select_option("#trStart","L3")
    page.select_option("#trResume",root["id"])
    page.select_option("#trMode","overlay")
    page.click("#trEventAdd")
    assert page.locator('[name=action]').input_value()=="focus"
    assert page.locator('[name=index]').input_value()=="2"
    save()
    viewport=page.viewport_size
    for width in (960,1440):
        page.set_viewport_size({"width":width,"height":1500})
        check_full_height(page)
        for header in (".pool-card h3",".tl-card h3"):
            assert page.locator(header).evaluate("el=>el.scrollWidth<=el.clientWidth")
        assert page.locator("#trAiPick").is_visible()
    if os.environ.get("TRACK_SCREENSHOT"):
        page.locator(".tl-top").screenshot(path=os.environ["TRACK_SCREENSHOT"])
    page.set_viewport_size(viewport)
    page.click('[data-script-panel="pack"]')
    assert "旧版兼容" not in page.locator(".od-pick").inner_text()
    assert not page.locator(".od-pick details, .pspk[data-pk=default]").count()
    assert page.locator(".pspk[data-pk=none]").count() == 1
    assert page.evaluate("DirectorUI.currentPack('collage-stack').id") == "od-weekend"
    assert page.evaluate("DirectorUI.currentPack('default').id") == "od-explain"
    assert page.evaluate("DirectorUI.currentPack('missing-preset').id") == "od-explain"
    assert page.evaluate("DirectorUI.currentPack('none').id") == "none"
    assert page.evaluate("""() => {
        const box=document.createElement("template")
        box.innerHTML=DirectorUI.draft({packaging_choice:"peach-soft"})
        return box.content.querySelector("#odDraftPack").value
    }""") == "od-peach"
    page.select_option("#odKind","tutorial")
    page.wait_for_function("()=>document.querySelector('.od-pick').innerText.includes('推荐 操作台')")
    page.locator('[data-pk="od-tutorial"]').click()
    page.wait_for_selector('.pspk.on[data-pk="od-tutorial"]')
    for pid in ("od-sandbox","od-console","od-verdict","od-dispatch","od-night","od-focus","od-column","od-weekend","od-practice","od-shapes","od-story","od-peach","od-watercolor","od-swiss",
                "od-glass","od-variety","od-typewriter"):
        page.click(f'.pspk[data-pk="{pid}"]')
        page.wait_for_selector(f'.pspk.on[data-pk="{pid}"]')
        assert page.request.get(url+'/api/projects/shot-test').json()['project']['packaging']==pid
        assert page.evaluate('id=>{const t=document.createElement("template");t.innerHTML=DirectorUI.draft({packaging_choice:id});return t.content.querySelector("#odDraftPack").value}',pid)==pid
    page.locator('[data-od="audit"]').click()
    page.wait_for_selector('.od-reader [data-od="review"]')
    page.click('.od-reader [data-od="review"]')
    page.wait_for_selector("#odDialog[open]")
    page.keyboard.press("Escape")
    page.wait_for_selector("#odDialog[open]",state="detached")
    assert page.is_visible('.od-reader [data-od="review"]')
    page.click('#odClose')
    if page.evaluate('!!LIB.private_preferences'):
        page.click('.ps-card-head [data-od="preferences"]')
        page.wait_for_selector('.od-reader h2:has-text("剪辑偏好")')
        page.click('#odClose')
    page.click(".flow details > summary")
    page.click('.flow [data-od="usage"]')
    page.wait_for_selector('.od-reader h2:has-text("模型用量")')
    page.click('#odClose')
    page.evaluate("()=>showTab('presets')")
    page.wait_for_selector(".pnav")
    assert not page.locator('#ps-pack, .pnav [href="#ps-pack"], #presetBody .od-packages').count()
    page.evaluate("()=>showTab('library')")
    page.wait_for_selector("#libCapability")
    page.locator("#libBody").evaluate("el => el.scrollTop = 550")
    page.click('#libNav [data-sub="layouts"] + [data-sub="packaging"]')
    assert page.locator('#libNav [data-sub="packaging"] + [data-sub="bgcards"]').count() == 1
    page.wait_for_selector("#libBody .od-packages")
    assert page.locator("#libBody").evaluate("el => el.scrollTop") == 0
    assert page.locator('#libBody [href="/api/packaging/template-sample"]').count() == 1
    cards=page.locator('.od-packages .pkgrid').first
    assert cards.locator('.od-feature h3').all_text_contents()==[
        "随行手记","操作台","纸上讲解","夜行胶片","光标课堂","墨绿专栏","周末拼贴","薄荷练习册","几何拆解","浅底推演","暗场任务台","侧签实测","调度图解","暖纸故事","杏桃种草","水彩读书","瑞士干货",
        "雾光发布","反转综艺","黑金打字"]
    assert len(set(cards.locator('.od-scene').all_inner_texts()))==20
    assert cards.locator('.od-line>b').all_text_contents()==["Vlog","教程","解说"]*3+["解说","教程","解说","教程","Vlog","解说","解说","教程"]+["解说"]*3
    for key, transition in (("story","翻页"),("peach","叠化"),("watercolor","水墨"),("swiss","向左擦除"),
                            ("glass","模糊"),("variety","弹跳"),("typewriter","叠化")):
        card=cards.locator(f".od-feature:has(.od-{key})")
        assert transition in card.locator("details").text_content()
        assert card.locator("details p").all_text_contents()[1].startswith("字幕")
    if os.environ.get("PACK_SCREENSHOT"):
        page.set_viewport_size({"width":1440,"height":1480})
        cards.screenshot(path=os.environ["PACK_SCREENSHOT"])
    for width, columns in ((768, 3), (1440, 4), (1600, 5), (1920, 6), (960, 4)):
        page.set_viewport_size({"width":width,"height":1050})
        page.wait_for_function("""([width, columns]) => {
            const grid = document.querySelector('.od-packages .pkgrid');
            return window.innerWidth === width && grid?.firstElementChild &&
                [...grid.children].filter(card =>
                    card.offsetTop === grid.firstElementChild.offsetTop).length === columns;
        }""", arg=[width, columns], timeout=3000)
        assert cards.evaluate('el=>el.scrollWidth<=el.clientWidth')
        assert cards.locator('.od-scene').evaluate_all('els=>els.every(el=>el.scrollHeight<=el.clientHeight+1)')
        assert cards.locator(".od-feature").evaluate_all("""items => items.every(el =>
            el.scrollWidth <= el.clientWidth + 1 && el.querySelector('.od-pack-play').clientHeight >= 96)""")
    assert not page.locator('.od-packages details').first.evaluate("e=>e.open")
    check_delayed_library_response(page)
    check_package_previews(page, cards)
    check_package_management(page, url)
    assert not errors,errors


@patch.dict(os.environ)
def test_track_ui():
    with tempfile.TemporaryDirectory() as work:
        os.environ["ONEDRAFT_DATA_DIR"] = str(Path(work)/"data")
        os.environ["ONEDRAFT_HOME"] = str(Path(work)/"home")
        sys.path.insert(0, str(ROOT/"workbench"))
        import server
        from capture import find_chrome

        class LocalServer(ThreadingHTTPServer):
            request_queue_size = 128

        from test_cut_delivery import media
        media(Path(work))

        class Files(server.H):
            def send_file(self, f):
                # Use the local ranged media handler without writing to a real project.
                if str(f).endswith("/shot-test/raw/demo.mp4"):
                    return super().send_file(Path(work) / "a.mp4")
                if str(f).endswith("/shot-test/work/preview.mp4"):
                    return super().send_file(Path(work) / "b.mp4")
                return super().send_file(f)

        project = Path(work) / "shot-test"
        (project / "work").mkdir(parents=True)
        project_settings = {"id": "shot-test", "title": "同页讲解", "mode": "talking",
                            "script": "script.json", "aspect": "16x9", "screens": {}}
        (project/"raw").mkdir()
        for name in ("book.png","demo.mp4"):
            (project/"raw"/name).touch()
        items = ["找原句", "看语境", "再复述"]
        lines = [{"id": f"L{i+1}", "text": text, "visual": {"type": "layout", "layout": "boil-list",
                  "data": {"title": "阅读", "items": items[:i+1]}}} for i, text in enumerate(items)]
        lines = [{**lines[0], "keywords":["找原句"],
                  "kw_fx":{"找原句":{"huazi":"很长的花字选项"*10}}}, {**lines[1], "keywords":["看语境"]}, lines[2]]
        intervals = [{"id": l["id"], "start": 3*i, "end": 3*i+2, "span_end": 3*i+3}
                     for i, l in enumerate(lines)]
        (project / "project.json").write_text(json.dumps(project_settings))
        (project / "script.json").write_text(json.dumps({"lines": lines, "edit_design": {"hold_layouts": True}}))
        (project / "work/align.json").write_text(json.dumps(intervals))
        with patch.object(server, "PREVIEW", Path(work)/"previews"), \
                patch.object(server.P, "PROJECTS", Path(work)), LocalServer(("127.0.0.1", 0), Files) as httpd, sync_playwright() as pw:
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            browser = pw.chromium.launch(executable_path=find_chrome())
            try:
                exercise(browser.new_page(viewport={"width": 1440, "height": 960}),
                         f"http://127.0.0.1:{httpd.server_port}")
            finally:
                browser.close()
                httpd.shutdown()
                thread.join()


if __name__ == "__main__":
    test_track_ui()
