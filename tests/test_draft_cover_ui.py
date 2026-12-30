"""Check cover actions using real metadata writes in an isolated draft folder."""
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright, expect


def check(page, meta):
    page.click('button[data-tab="drafts"]')
    card = page.locator('[data-card="example"]')
    cover = card.locator(".dcov")
    stage = cover.locator("button[data-stage]")
    archive = cover.locator("[data-arch]")
    card.wait_for()
    assert not card.locator("select.stsel, .dfh").count()
    assert card.locator(".chips .chip").all_text_contents() == ["竖版 9:16", "B站"]
    other = page.locator('[data-card="photos"] .dcov')
    expect(other.locator(".covn")).to_have_text("2 张")
    other.locator("button[data-stage]").click()
    expect(other.locator(".draft-stage-options")).to_be_visible()
    assert not page.locator(".covall").count()
    page.keyboard.press("Escape")
    page.mouse.move(1, 1)
    expect(stage).to_have_text("选题")
    expect(archive).to_have_css("opacity", "0")
    cover.hover()
    expect(archive).to_have_css("opacity", "1")
    box = cover.bounding_box()
    for control, top in ((stage, True), (archive, False)):
        pos = control.bounding_box()
        assert 0 <= box["x"] + box["width"] - pos["x"] - pos["width"] <= 16
        offset = pos["y"] - box["y"]
        assert 0 <= (offset if top else box["height"] - offset - pos["height"]) <= 16
    stage.click()
    menu = cover.locator(".draft-stage-options")
    expect(menu).to_be_visible()
    page.keyboard.press("Escape")
    expect(menu).to_be_hidden()
    stage.click()
    menu.get_by_text("待发布", exact=True).click()
    expect(stage).to_have_text("待发布")
    assert json.loads(meta.read_text())["stage"] == "待发布"
    stage.click()
    menu.get_by_text("自动", exact=False).click()
    expect(stage).to_have_text("选题")
    assert "stage" not in json.loads(meta.read_text())
    cover.hover()
    archive.click()
    expect(card).to_have_count(0)
    page.click("#dArchTab")
    expect(archive).to_have_text("还原")
    archive.click()
    expect(card).to_have_count(0)
    assert not json.loads(meta.read_text()).get("archived")


def check_spacing(page):
    # Use the actual card renderer with a mix of short topics and taller drafts.
    sample = page.evaluate("DRAFTS.cards.find(c => c.id === 'example')")
    stages = ["选题", "创作中", "待发布", "已发布"]
    cards = [{**sample, "id": f"test-{i}", "updated": 20-i,
              "stage": stages[min(i//4, 3)], "note": "第一行\n" * (9 if i == 0 else i % 3)}
             for i in range(16)]
    page.route("**/api/drafts", lambda r: r.fulfill(json={
        "cards": cards, "stages": stages, "platforms": []}))

    def verify(count):
        page.wait_for_function("""count => {
            const grid = document.querySelector('.dgrid')
            if (!grid || grid.children.length !== count) return false
            const cols = new Map()
            for (const item of grid.children) {
                const r = item.getBoundingClientRect()
                const prev = cols.get(r.left)
                if (prev && (r.top - prev < 15 || r.top - prev > 18.1)) return false
                if (!prev && Math.abs(r.top - grid.getBoundingClientRect().top) > 1) return false
                cols.set(r.left, r.bottom)
            }
            return grid.scrollWidth <= grid.clientWidth + 1 &&
                   grid.getBoundingClientRect().bottom >= Math.max(...cols.values()) - 1
        }""", arg=count, timeout=2500)

    page.set_viewport_size({"width": 1120, "height": 850})
    page.click('#dStage [data-s="全部"]')
    verify(16)
    assert page.locator(".dgrid .dfc").evaluate_all("""els => {
        const [a,b,c,d] = els.map(el => el.getBoundingClientRect())
        return a.left < b.left && b.left < c.left && d.left === b.left && d.top < a.bottom
    }""")
    details = page.locator('[data-card="test-4"] details.dsec').first
    for opened in (True, False):
        details.evaluate("(el, value) => { el.open = value }", opened)
        verify(16)
    for width in (1450, 830, 390, 1120):
        page.set_viewport_size({"width": width, "height": 850})
        verify(16)
    page.click('#dStage [data-s="选题"]')
    verify(4)
    page.click('#dView [data-v="list"]')
    expect(page.locator(".dlist [data-row]")).to_have_count(4)
    page.click('#dView [data-v="card"]')
    verify(4)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(ONEDRAFT_HOME=tmp, ONEDRAFT_DATA_DIR=str(Path(tmp)/"data"))
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"workbench"))
        import server
        from capture import find_chrome
        scripts = Path(tmp)/"scripts"
        item = scripts/"example"
        item.mkdir(parents=True)
        meta = item/"draft.json"
        meta.write_text(json.dumps({"topic": "写作练习", "platform": ["B站"], "aspect": "9x16"}))
        (item/"script.json").write_text(json.dumps({"target_duration": 60, "packaging_preset": "od-verdict"}))
        photos = scripts/"photos"
        photos.mkdir()
        (photos/"draft.json").write_text('{"topic":"拍摄练习","aspect":"16x9"}')
        for name in ("cover.jpg", "cover2.jpg"):
            (photos/name).touch()
        with (patch.object(server.D, "SCRIPTS", scripts),
              patch.object(server.D, "url", return_value="/web/talk-host.svg"),
              server.Server(("127.0.0.1",0),server.H) as httpd, sync_playwright() as pw):
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            browser = pw.chromium.launch(executable_path=find_chrome())
            try:
                page = browser.new_page()
                page.set_default_timeout(5000)
                page.route("**/api/update/check*", lambda r: r.fulfill(json={}))
                page.goto(f"http://127.0.0.1:{httpd.server_port}")
                check(page, meta)
                check_spacing(page)
            finally:
                browser.close()
                httpd.shutdown()


if __name__ == "__main__":
    main()
