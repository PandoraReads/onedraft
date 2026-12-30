"""Offline checks for OneDraft confirmations, text entry and notifications."""
from pathlib import Path
import re
import sys
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "workbench" / "web"
sys.path.insert(0, str(ROOT / "motion" / "tools"))
from capture import find_chrome


def test_no_native_questions():
    for source in [*WEB.glob("*.js"), *WEB.glob("*.html")]:
        assert not re.search(r"\b(?:alert|confirm|prompt)\s*\(", source.read_text()), source.name


def test_questions():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=find_chrome())
        try:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.set_default_timeout(3000)
            page.set_content('<button id="source">编辑</button><div class="toast" id="toast" hidden></div>')
            for css in ["app", "theme", "dialogs"]:
                page.add_style_tag(path=WEB / (css + ".css"))
            for js in ["icons", "dialogs"]:
                page.add_script_tag(path=WEB / (js + ".js"))
            page.evaluate("""() => {
                window.calls=[];
                document.addEventListener('keydown', e=>{if(e.key==='Escape') calls.push('escaped')});
                document.querySelector('#source').onclick=async()=>{
                    calls.push(await odConfirm('删除项目？','<img src=x>'+'长'.repeat(100),'删除',{danger:true}));
                };
            }""")
            for width, height, theme in [(360, 600, "garden"), (1440, 850, "studio")]:
                page.set_viewport_size({"width":width, "height":height})
                page.evaluate("t=>document.documentElement.dataset.theme=t", theme)
                notice = page.locator("#toast")
                notice.evaluate("e => { e.hidden = false; e.textContent = '已推送到剪映草稿箱' }")
                assert notice.evaluate("e => getComputedStyle(e).borderRadius") == ("10px" if theme == "studio" else "8px")
                notice.evaluate("e => e.hidden = true")
                page.click("#source")
                box = page.locator("#odDialog[open]")
                box.wait_for()
                assert box.get_by_role("heading").inner_text() == "删除项目？"
                assert "<img src=x>" in box.inner_text() and box.locator("img").count() == 0
                assert box.evaluate("e=>e.scrollWidth<=e.clientWidth")
                assert page.evaluate("document.activeElement.id") == "odCancel"
                bounds = box.bounding_box()
                assert abs(bounds["x"] + bounds["width"] / 2 - width / 2) < 2
                assert abs(bounds["y"] + bounds["height"] / 2 - height / 2) < 2
                page.keyboard.press("Escape")
                page.wait_for_function("document.activeElement.id==='source'")
                page.click("#source")
                page.mouse.click(4, 4)
                page.wait_for_selector("#odDialog[open]", state="detached")
            assert page.evaluate("calls") == [False] * 4
            page.evaluate("""() => {
                odForm('存为版式', '素材库', '保存', [
                    {key:'name',label:'名称',value:'样式'},
                    {key:'token',label:'密钥',type:'password'},
                    {key:'hint',label:'说明',type:'textarea'}
                ]).then(x=>window.answer=x);
            }""")
            assert page.get_by_label("名称").input_value() == "样式"
            assert page.get_by_label("密钥").get_attribute("type") == "password"
            page.get_by_label("说明").fill("两行\n说明")
            page.click("#odAccept")
            page.wait_for_function("window.answer?.name==='样式'")
            assert page.evaluate("answer.hint") == "两行\n说明"
            page.evaluate("""() => {
                odInput("修改昵称", "昵称", "旧名").then(x=>window.cancelled=x);
            }""")
            page.get_by_label("昵称", exact=True).fill("新名")
            page.click("#odCancel")
            page.wait_for_function("window.cancelled===null")
            page.evaluate("""() => {
                odConfirm("推送剪映？", "生成一份草稿。", "推送").then(x=>window.accepted=x);
                odConfirm("重复请求", "不应自动执行", "确认").then(x=>window.duplicate=x);
            }""")
            assert page.evaluate("duplicate===false")
            page.click("#odAccept")
            page.wait_for_function("window.accepted===true")
            assert not errors, errors
        finally:
            browser.close()


if __name__ == "__main__":
    test_no_native_questions()
    test_questions()
