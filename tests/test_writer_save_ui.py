"""Exercise save, retry and a close racing the previous request in Chromium."""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"workbench"), str(ROOT/"motion/tools")]
from capture import find_chrome


def test_writer():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=find_chrome())
        for mode in ("fail", "timeout", "retype"):
            page = browser.new_page()
            page.set_content("""<div id="wrFull"><div id="wfDoc">
                <p class="ln" data-id="L1">编辑内容</p></div><div id="wfSaved"></div>
                <div id="wrNote"></div></div>""")
            page.add_script_tag(content="""const $=(s,d=document)=>d.querySelector(s),
              $$=(s,d=document)=>[...d.querySelectorAll(s)],esc=x=>x,stopWatch=()=>{},state={};""")
            page.add_script_tag(path=str(ROOT/"workbench/web/writer.js"))
            result = page.evaluate("""async mode => {
                const writes=[];
                let finish
                window.api=async (path,args)=>{
                  writes.push(args.changes[0].after);
                  if(mode==="fail")throw Error("保存失败")
                  if(writes.length===1) return new Promise((ok,fail)=>{
                    finish=()=>mode==='timeout'?fail(Error("网络超时")):ok({voice:{}})
                  })
                  return {voice:{}}
                }
                WRS.st={voice:{lines:[{id:"L1",text:"旧稿"}]}}
                WRS.cid="test"
                WRS.dirty.add("L1")
                const first = mode==="fail"?null:wrSave()
                if(mode==="retype"){
                  $(".ln").textContent="最后输入"
                  WRS.dirty.add("L1")
                }
                const closing=wrClose()
                await Promise.resolve()
                if(finish) finish()
                await Promise.all([first,closing])
                return {open:!!$("#wrFull"),dirty:WRS.dirty.size,writes}
            }""", mode)
            if mode=="retype":
                assert result == {"open":False,"dirty":0,"writes":["编辑内容","最后输入"]}
            else:
                assert result == {"open":True,"dirty":1,"writes":["编辑内容"]}
            page.close()
        browser.close()


if __name__=="__main__":
    test_writer()
