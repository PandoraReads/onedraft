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
RETIRED_THEMES = frozenset({"art-deco", "cobalt-panel", "ruled-margin"})


def check_layout_sections(page):
    assert page.locator(".lgrid").count() == 2
    assert page.locator("h2.sec:has(+ .lgrid)").count() == 1
    assert page.evaluate("""() => {
        const visible = LIB.layouts.filter(l => l.previewable)
        const latest = Math.max(...visible.filter(l=>!l.custom).map(l=>l.batch))
        const ids = [...document.querySelectorAll('.lcard')].map(c=>c.dataset.name)
        const recent = visible.filter(l => !l.custom && l.batch === latest)
        const first = document.querySelector('.lgrid')
        return ids.length === visible.length && new Set(ids).size === visible.length &&
            first.children.length === recent.length &&
            recent.every(l=>[...first.children].some(c=>c.dataset.name===l.name))
    }""")
    page.select_option("#libCapability", "resume")
    page.select_option("#libIntentSel", "time")
    assert page.locator(".lgrid").count() == 1
    assert page.locator('.lcard[data-name="bo-timeline"]').count() == 1
    assert not page.locator("h2.sec:has(+ .lgrid)").count()
    page.select_option("#libIntentSel", "")
    page.select_option("#libCapability", "")


def check_card_sizes(page):
    original = page.viewport_size
    for aspect in ("16x9", "9x16"):
        page.click(f'#segAspect [data-v="{aspect}"]')
        for width in (960, 1150, 1280, 1366, 1440, 1920, 768):
            page.set_viewport_size({"width": width, "height": 900})
            metrics = page.locator(".lgrid").evaluate_all("""grids => {
                const grid = grids.find(g=>g.children.length >= 12)
                const cards = [...grid.children]
                const first = cards[0]
                const frame = first.querySelector('.frame').getBoundingClientRect()
                return [cards.filter(c=>c.offsetTop === first.offsetTop).length,frame.width,frame.height,
                        grids.every(g=>g.scrollWidth<=g.clientWidth+1)]
            }""")
            columns, w, h, fits = metrics
            assert fits and columns >= (4 if width >= 960 else 3), (width,metrics)
            if aspect == "9x16":
                assert w >= 205 and h <= 336 and abs(w/h - 3/4) < .02, (width,metrics)
                if width == 1440:
                    assert columns == 6, metrics
            else:
                assert abs(w/h - 16/9) < .02, (width,metrics)
            assert page.locator(".lgrid .newtag").evaluate_all("""tags =>
                tags.length > 0 && tags.every(tag => {
                    const frame = tag.closest(".lcard").querySelector(".frame")
                    return tag.getBoundingClientRect().top >= frame.getBoundingClientRect().bottom
                })"""), (width,aspect)
    page.set_viewport_size(original)


def check_portrait_previews(page, card):
    page.click('#segAspect [data-v="9x16"]')
    card.hover()
    card.frame_locator("iframe").locator('#root[data-height="1440"]').wait_for(state="attached")
    card.click()
    page.frame_locator("#mBig iframe").locator('#root[data-height="1920"]').wait_for(state="attached")
    page.locator("#mBig").locator("..").get_by_role("button", name="关闭", exact=True).click()
    page.click('#libTalk [data-mode="talk"]')
    card.hover()
    card.frame_locator("iframe").locator('#root[data-height="1440"]').wait_for(state="attached")
    assert card.evaluate("""el => {
        const box = sel => el.querySelector(sel).getBoundingClientRect()
        const frame = box('.frame'), host = box('.ot-host')
        const top = (host.top-frame.top)/frame.height
        return top >= 0.09 && top <= 0.12 && host.bottom <= box('.ot-art').top &&
            box('.ot-art').bottom <= box('.ot-sub').top
    }""")
    page.click('#libTalk [data-mode="plain"]')
    page.click('#segAspect [data-v="16x9"]')


def check_portrait_titles(page):
    page.click('#segAspect [data-v="9x16"]')
    titles = page.locator('.lgrid.portrait .cap b')
    assert titles.count() > 0
    assert titles.evaluate_all("""items => {
        const fits = title => title.offsetHeight <= 3 * parseFloat(getComputedStyle(title).lineHeight) + 1
            && title.scrollWidth <= title.clientWidth + 1
        if (!items.every(fits)) return false
        const sample = items[0].cloneNode(false)
        sample.textContent = '这是一个很长的自定义动效版式标题'.repeat(6)
        items[0].after(sample)
        const limited = fits(sample) && sample.scrollHeight > sample.clientHeight
        sample.remove()
        return limited
    }""")
    page.click('#segAspect [data-v="16x9"]')
    assert page.locator('.lgrid.landscape .cap').first.evaluate("el => getComputedStyle(el).flexDirection === 'row'")


def check_toolbar_states(page):
    for theme in ("garden", "studio"):
        if page.get_attribute("html", "data-theme") != theme:
            page.click("#themeTog")
        assert page.locator(".od-layout-tools .seg").evaluate_all("""groups =>
            groups.length === 2 && groups.every(group => {
                const selected = group.querySelector('button[aria-pressed=true]')
                const other = group.querySelector('button[aria-pressed=false]')
                return selected?.classList.contains('on') && other &&
                    getComputedStyle(selected).backgroundColor !== getComputedStyle(other).backgroundColor
            })""")
        assert page.locator(".od-layout-filters select").evaluate_all("""fields =>
            fields.every(field => getComputedStyle(field).backgroundColor !== 'rgb(255, 255, 255)')""")
        page.wait_for_function("""() => {
            const search = getComputedStyle(document.querySelector('#libMotionSearch'));
            const filter = getComputedStyle(document.querySelector('#libCapability'));
            return ['backgroundColor','borderColor','borderRadius','height'].every(key=>search[key]===filter[key]);
        }""")
    page.click("#themeTog")
    follow = page.locator("#libFollow")
    follow.check()
    assert follow.is_checked()
    follow.uncheck()
    assert not follow.is_checked()


def check_layout_controls(page):
    page.wait_for_selector("#libIntentSel")
    check_toolbar_states(page)
    check_layout_sections(page)
    check_card_sizes(page)
    check_portrait_titles(page)
    for width in (1440, 960, 768):
        page.set_viewport_size({"width": width, "height": 900})
        ability = page.locator("#libCapability").bounding_box()
        intent = page.locator("#libIntentSel").bounding_box()
        assert abs(ability["y"] - intent["y"]) < 1
        assert ability["x"] + ability["width"] < intent["x"]
        assert 150 <= ability["width"] <= 250 and intent["width"] >= 220
        assert page.locator("#libBody").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    for width in (1440, 768, 390):
        page.set_viewport_size({"width":width,"height":900})
        boxes = [page.locator(selector).bounding_box()
                 for selector in ("#libMotionSearch","#libCapability","#libIntentSel")]
        search, ability, intent = boxes
        assert search["width"] < 200
        assert search["x"] + search["width"] < ability["x"] < intent["x"]
        assert all(abs(box["y"] - search["y"]) < 1 and box["height"] == search["height"] for box in boxes)
        assert page.locator("#libBody").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    page.set_viewport_size({"width": 1440, "height": 960})
    page.click("#libThemeToggle")
    themes = page.locator("#libThemes .schip")
    assert themes.count() == page.evaluate("LIB.styles.length")
    assert RETIRED_THEMES.isdisjoint(themes.evaluate_all("buttons => buttons.map(b => b.dataset.v)"))
    assert RETIRED_THEMES.isdisjoint(page.evaluate("LIB.styles.map(s => s.name)"))
    assert not page.locator("#libThemes .sbl, #libThemes .fav").count()
    assert themes.evaluate_all("""buttons => {
        const names = buttons.map(b => b.dataset.v)
        return new Set(names).size === names.length &&
            buttons.every((b,i) => i === 0 || buttons[i-1].textContent.localeCompare(b.textContent, 'zh') <= 0)
    }""")
    choice = page.locator("#libThemes .schip:not(.on)").first
    name = choice.inner_text()
    choice.click()
    assert name in page.inner_text("#libThemeToggle")
    assert page.evaluate("""() => {
        const colors = selector => [...document.querySelectorAll(selector)].map(el => el.style.backgroundColor)
        const current = colors('#libThemeToggle .sw i')
        return current.length > 0 && current.join() === colors('#libThemes .on .sw i').join()
    }""")
    assert not page.locator("#spick").count()
    page.click("#libThemeToggle")
    assert not page.is_visible("#libThemes")
    page.select_option("#libCapability", "reveal")
    page.select_option("#libIntentSel", "number")
    assert page.locator(".lcard").count() == page.evaluate(
        "LIB.layouts.filter(l=>l.intents?.includes('number') && l.capabilities?.events?.includes('reveal')).length")
    page.click('#segAspect [data-v="9x16"]')
    assert page.get_attribute('#segAspect [data-v="9x16"]', "aria-pressed") == "true"
    assert page.input_value("#libCapability") == "reveal"
    assert page.input_value("#libIntentSel") == "number"
    page.click('#segAspect [data-v="16x9"]')
    page.select_option("#libCapability", "")


def check_talk_positions(page):
    options = page.locator("#otPosition option")
    assert options.all_text_contents() == ["左侧分区", "右侧分区", "右上小窗", "右下小窗"]
    assert "人物试排" in page.locator("#otPosition").locator("..").inner_text()
    host = page.locator("#otStage .ot-host")

    def bounds(value):
        page.select_option("#otPosition", value)
        assert page.get_attribute("#otStage", "data-position") == value
        return host.evaluate("""el => {
            const r = el.getBoundingClientRect(), stage = el.parentElement
            const b = stage.getBoundingClientRect(), css = getComputedStyle(el)
            const art = stage.querySelector('.ot-art').getBoundingClientRect()
            const caption = stage.querySelector('.ot-sub').getBoundingClientRect()
            return {x:(r.x+r.width/2-b.x)/b.width, y:(r.y+r.height/2-b.y)/b.height,
                edge:Math.min(r.left-b.left,b.right-r.right)/b.width, bottom:(b.bottom-r.bottom)/b.height,
                top:(r.top-b.top)/b.height, aboveArt:r.bottom <= art.top && art.bottom <= caption.top,
                ratio:r.width/r.height, radius:parseFloat(css.borderTopLeftRadius)/r.width,
                besideArt:r.right < art.left || r.left > art.right, belowArt:r.top >= art.bottom,
                clearCaption:r.bottom < caption.top || r.left > caption.right}
        }""")

    for pos in ("auto", "right"):
        side = bounds(pos)
        assert 0.65 < side["ratio"] < 0.9 and 0 < side["radius"] < 0.1
        assert 0.06 < side["edge"] < 0.08 and side["besideArt"]
        assert side["x"] < 0.25 if pos == "auto" else side["x"] > 0.75
    assert bounds("tr")["y"] < 0.3
    page.fill("#otLine", "学习外语时先从熟悉的场景开始")
    right = bounds("br")
    assert right["x"] > 0.75 and 0.04 < right["bottom"] < 0.08 and right["clearCaption"]
    page.click('#otAspect [data-value="9x16"]')
    page.wait_for_selector("#otPlay:enabled")
    assert options.all_text_contents() == ["上方分区", "右上分区", "右上小窗", "下方小窗"]
    assert page.input_value("#otPosition") == page.get_attribute("#otStage", "data-position") == "bc"
    def check_art_fit():
        assert page.locator("#otStage iframe").evaluate("""frame => {
            const art = frame.parentElement.getBoundingClientRect()
            const root = frame.contentDocument.querySelector('#root[data-core-height]')
            const scale = frame.getBoundingClientRect().height / Number(root.dataset.height)
            const top = parseFloat(getComputedStyle(root).getPropertyValue('--od-core-top'))
            return Math.abs(art.height - scale * Number(root.dataset.coreHeight)) < 1 &&
                Math.abs(frame.getBoundingClientRect().top + top * scale - art.top) < 1
        }""")

    upper = bounds("auto")
    assert 0.09 <= upper["top"] <= 0.12 and upper["aboveArt"]
    assert abs(upper["x"]-0.5) < 0.005 and abs(upper["ratio"]-1) < 0.005
    check_art_fit()
    bounds("tr")
    assert page.locator("#otStage iframe").evaluate(
        "f => f.offsetHeight === document.getElementById('otStage').clientHeight")
    bottom = bounds("bc")
    check_art_fit()
    assert abs(bottom["x"]-0.5) < 0.005 and 0.65 < bottom["y"] < 0.8
    assert abs(bottom["ratio"]-1) < 0.005 and 0 < bottom["radius"] < 0.1
    assert bottom["belowArt"] and bottom["clearCaption"]
    page.click('#otAspect [data-value="16x9"]')
    page.wait_for_selector("#otPlay:enabled")
    assert "下方小窗" not in options.all_text_contents()
    assert page.input_value("#otPosition") == page.get_attribute("#otStage", "data-position") == "br"


def check_player_budget(page):
    page.wait_for_selector(".lcard iframe")
    assert page.locator(".lcard iframe").count() <= 3
    page.wait_for_selector(".lcard img.od-cover", timeout=15000)
    for index in (18, 36, 54, 0):
        card = page.locator(".lcard").nth(index)
        card.evaluate("e=>e.scrollIntoView({block:'start'})")
        page.wait_for_timeout(400)
        assert 0 < page.locator(".lcard iframe").count() <= 3
        assert page.locator(".lcard iframe").evaluate_all("""els=>els.every(e=>{
            const q=e.closest('.lcard').getBoundingClientRect()
            const b=document.querySelector('#libBody').getBoundingClientRect()
            return q.bottom>b.top && q.top<Math.min(b.bottom,innerHeight)
        })""")
    page.locator(".lcard").first.hover()
    page.locator(".lcard").first.locator("iframe").wait_for()
    page.locator(".lcard").first.click()
    page.wait_for_selector("#mBig iframe")
    assert not page.locator(".lcard iframe").count()
    page.evaluate("closeModal()")
    page.wait_for_selector(".lcard iframe")
    page.uncheck("#libAutoplay")
    page.wait_for_timeout(300)
    assert not page.locator(".lcard iframe").count()
    page.check("#libAutoplay")
    page.wait_for_selector(".lcard iframe")
    page.click('[data-tab="home"]')
    assert not page.locator(".lcard iframe").count()
    page.click('[data-tab="library"]')
    page.wait_for_selector(".lcard iframe")


def check_search_and_detail(page):
    page.select_option("#libIntentSel", "")
    search = page.locator("#libMotionQuery")
    search.click()
    assert search.evaluate("""el => {
        const style = getComputedStyle(el);
        return style.outlineStyle === 'none' && style.boxShadow === 'none';
    }""")
    search.fill("中英一起亮，最后遮住中文让观众回想")
    page.get_by_role("button",name="搜索动效",exact=True).click()
    page.wait_for_selector(".motion-hit")
    assert "phrase-gloss" in page.locator(".lcard").evaluate_all("rows=>rows.slice(0,3).map(r=>r.dataset.name)")
    page.select_option("#libIntentSel", "time")
    page.wait_for_selector(".motion-search-empty")
    page.select_option("#libIntentSel", "")
    page.wait_for_selector(".motion-hit")
    search.fill("织梦水母漫游土星")
    search.press("Enter")
    page.wait_for_selector(".motion-search-empty")
    assert not page.locator(".lcard").count()
    page.locator("[data-clear-motion]").click()
    assert page.locator(".lcard").count() > 100

    page.select_option("#libIntentSel", "number")
    page.locator('.lcard[data-name="hero-stat"]').click()
    page.wait_for_selector('#mBig[data-ready="true"]')
    assert page.locator("#mStyle").evaluate("""group => {
        const style = getComputedStyle(group);
        const buttons = [...group.querySelectorAll('button')];
        return style.backgroundColor === 'rgba(0, 0, 0, 0)' &&
            !group.classList.contains('seg') && buttons.length === LIB.styles.length &&
            buttons.every(b => b.classList.contains('schip') && b.querySelector('.sw i')) &&
            buttons.filter(b => b.getAttribute('aria-pressed') === 'true').length === 1;
    }""")
    page.click("#mPause")
    page.evaluate("""() => {
        const t=document.querySelector('#mBig iframe').contentWindow.__timelines.root;
        t.seek(1.25);
    }""")
    page.locator("#mData").fill('{"number":"99","title":"未提交试配"}')
    page.click('#mAspect [data-v="9x16"]')
    page.wait_for_selector('#mBig[data-ready="true"]')
    assert page.locator("#mBig iframe").evaluate("""f=>{
        const t=f.contentWindow.__timelines.root
        return t.paused() && Math.abs(t.time()-1.25)<1/30 && f.contentDocument.querySelector('#root').dataset.height==='1920'
    }""")
    assert "未提交试配" in page.locator("#mData").input_value()
    page.locator("#mStyle button:not(.on)").first.click()
    page.wait_for_selector('#mBig[data-ready="true"]')
    assert page.locator("#mBig iframe").evaluate("f=>Math.abs(f.contentWindow.__timelines.root.time()-1.25)<1/30")
    page.click('#mAspect [data-v="3x4"]')
    page.wait_for_selector('#mBig[data-ready="true"]')
    page.frame_locator("#mBig iframe").locator('#root[data-height="1440"]').wait_for(state="attached")
    page.click("#mApply")
    page.wait_for_selector('#mBig[data-ready="true"]')
    assert page.locator("#mBig iframe").evaluate("f=>f.contentWindow.__OC_VARS.number==='99'")
    page.evaluate("closeModal()")
    assert page.get_attribute('#segAspect [data-v="16x9"]',"aria-pressed")=="true"
    assert not page.locator(".motion-hit").count()
    page.select_option("#libIntentSel", "")


def exercise(page, url):
    errors = []
    uploads = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_default_timeout(6000)
    page.route("**/api/update/check*", lambda route: route.fulfill(json={}))
    page.route("**/api/projects*", lambda route: route.fulfill(json=[]))
    def record_upload(request):
        if request.method != "POST" or request.url.endswith("/api/preview-layout"):
            return
        if request.url == url.rstrip("/") + "/api/agent/studio" and request.post_data_json == {"act": "list"}:
            return
        uploads.append(request.url)

    page.on("request", record_upload)
    page.add_init_script("""localStorage.setItem('od-tab','library');
        localStorage.setItem('od-ui', JSON.stringify({tab:'library',sub:'layouts'}));""")
    loads = []
    page.on("request", lambda r: loads.append(r.url) if r.url.endswith("/api/library") else None)
    page.goto(url)
    check_player_budget(page)
    assert len(loads) == 1, loads
    assert page.evaluate("Array.isArray(LIB.breakdowns)")
    check_layout_controls(page)
    check_search_and_detail(page)
    page.select_option("#libIntentSel", "number")
    card = page.locator('.lcard[data-name="hero-stat"]')
    check_portrait_previews(page, card)
    card.hover()
    card.locator("iframe").wait_for()
    page.click('#libTalk [data-mode="talk"]')
    assert page.get_attribute('#libTalk [data-mode="talk"]', "aria-pressed") == "true"
    card.hover()
    card.locator(".ot-host").wait_for()
    card.click()
    page.wait_for_selector("#otPlay:enabled")
    assert page.locator("#otLine").input_value()
    page.click("#otMute")
    page.click("#otPlay")
    page.wait_for_function("document.querySelector('#otSeek').valueAsNumber > 0.04")
    page.click("#otPlay")
    page.evaluate("""() => { const s=document.querySelector('#otSeek');
        s.value='.38'; s.dispatchEvent(new Event('input')); }""")
    page.click('#otAspect [data-value="9x16"]')
    page.wait_for_selector("#otPlay:enabled")
    assert abs(float(page.locator("#otSeek").input_value())-.38)<.025
    page.click('#otAspect [data-value="16x9"]')
    page.wait_for_selector("#otPlay:enabled")
    check_talk_positions(page)
    page.click('#otAspect [data-value="9x16"]')
    page.wait_for_selector("#otPlay:enabled")
    assert page.locator("#otStage").evaluate("e=>e.clientHeight>e.clientWidth")
    page.select_option("#otPosition", "bc")
    page.set_input_files("#otVideoFile", ROOT/"test_assets/talking_placeholder_1080x1920.mp4")
    page.wait_for_function("document.querySelector('#otStage video')?.readyState >= 2")
    assert page.locator("#otStage video").evaluate("v=>v.clientHeight === v.clientWidth && v.clientHeight > 0")
    page.click("#otPlay")
    page.wait_for_function("document.querySelector('#otStage video').currentTime > 0.1")
    assert not page.locator("#otStage .ot-sub").is_visible()
    page.click("#otReset")
    page.click("#otClose")
    assert not page.locator("#otStage").count()
    card.locator(".tpick").click()
    other = page.locator('.lcard:not([data-name="hero-stat"]) .tpick').first
    other.click()
    page.click("#otSequence")
    page.wait_for_selector("#otPlay:enabled")
    assert page.locator(".ot-shot").count() == 2
    page.click("#otMute")
    page.evaluate("""() => { const s=document.querySelector('#otSeek');
        s.value='.97'; s.dispatchEvent(new Event('input')); }""")
    page.click("#otPlay")
    page.wait_for_selector('.ot-shot:nth-child(2)[aria-current="true"]')
    page.click("#otClose")
    page.click('#libTalk [data-mode="plain"]')
    card.click()
    page.wait_for_selector("#mBig iframe")
    page.click("#mTalk")
    page.wait_for_selector("#otPlay:enabled")
    page.click("#otClose")
    page.evaluate("async () => { showTab('projects'); await openProject('shot-test'); }")
    page.wait_for_selector('.tl-pages .tl-sline')
    assert page.locator('.tl-script .tl-sline[data-line]').count() == 3
    assert page.locator('.tl-pages .tl-sline').count() == 1
    assert "L1–L3 同页" in page.locator('.tl-pages .tl-sline').inner_text()
    assert page.locator('.tl-pages .tl-sline').evaluate("e=>e.style.width==='100%'")
    assert not errors, errors
    assert not uploads, uploads


@patch.dict(os.environ)
def test_talk_preview():
    with tempfile.TemporaryDirectory() as work:
        os.environ["ONEDRAFT_DATA_DIR"] = str(Path(work)/"data")
        os.environ["ONEDRAFT_HOME"] = str(Path(work)/"home")
        sys.path.insert(0, str(ROOT/"workbench"))
        import server
        from capture import find_chrome

        class LocalServer(ThreadingHTTPServer):
            request_queue_size = 128

        project = Path(work) / "shot-test"
        (project / "work").mkdir(parents=True)
        project_settings = {"id": "shot-test", "title": "同页讲解", "mode": "talking",
                            "script": "script.json", "aspect": "16x9", "screens": {}}
        items = ["找原句", "看语境", "再复述"]
        lines = [{"id": f"L{i+1}", "text": text, "visual": {"type": "layout", "layout": "boil-list",
                  "data": {"title": "阅读", "items": items[:i+1]}}} for i, text in enumerate(items)]
        intervals = [{"id": l["id"], "start": 3*i, "end": 3*i+2, "span_end": 3*i+3}
                     for i, l in enumerate(lines)]
        (project / "project.json").write_text(json.dumps(project_settings))
        (project / "script.json").write_text(json.dumps({"lines": lines, "edit_design": {"hold_layouts": True}}))
        (project / "work/align.json").write_text(json.dumps(intervals))
        with patch.object(server, "PREVIEW", Path(work)/"previews"), \
                patch.object(server.P, "PROJECTS", Path(work)), LocalServer(("127.0.0.1", 0), server.H) as httpd, sync_playwright() as pw:
            for theme in RETIRED_THEMES:
                old = {"style": theme, "style_custom": True}
                current = {"style": "swiss", "style_custom": True}
                assert server.P.style_name(old) == "handdrawn-notes"
                assert Path(server.P._style_css(current, theme)).stem == "swiss"
                assert Path(server.P._style_css(old, "swiss")).stem == "swiss"
                server.preview_page("hero-stat", theme, "9x16", {"number": "42"})
                assert old["style"] == theme
            preview_css = list((Path(work)/"previews").glob("v2/*/style.css"))
            assert len(preview_css) == 1
            assert preview_css[0].read_bytes() == (ROOT/"motion/styles/handdrawn-notes.css").read_bytes()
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
    test_talk_preview()
