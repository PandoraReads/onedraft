#!/usr/bin/env python3
"""HTML 封面：按模板一次出小红书 3:4 + B站 16:9 + B站 4:3 三张。

用法:
  python3 covers/html/make_cover.py <封面任务.json>            # 出三张
  python3 covers/html/make_cover.py <封面任务.json> --sizes xhs

任务 json：
  {"template": "sticker" | "window" | "badge" | "number",
   "out": "scripts/<草稿文件夹>/cover",      # 相对数据目录（.app 版是 ~/Documents/OneDraft）；不写就放到任务文件旁边
   "name": "cover",                           # 文件名前缀 → cover_xhs.png / cover_b169.png / cover_b43.png
   "sizes": ["xhs", "b169", "b43"],
   "data": {...模板字段，见 covers/html/README.md...}}
人像不写就用 covers/assets/person/ 里的通用剪影占位（person_cut / person_white / person_black）；换成自己的照片见 covers/README.md。
浏览器：系统 Google Chrome，找不到再用 Playwright 自带 Chromium（和 motion/tools/capture.py 一样）。
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TPL = ROOT / "covers/html/cover.html"
PERSON = ROOT / "covers/assets/person"
SIZES = {"xhs": (1080, 1440), "b169": (1920, 1080), "b43": (1440, 1080)}
sys.path.insert(0, str(ROOT / "workbench")); sys.path.insert(0, str(ROOT / "motion/tools"))
import od_paths as OP


def uri(p, base):
    p = Path(p)
    if not p.is_absolute():
        p = (base / p) if (base / p).exists() else Path(OP.resolve(str(p)))
    return p.resolve().as_uri()


def make(spec_path, sizes=None):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    base = spec_path.parent
    d = dict(spec.get("data") or {})
    for k, f in (("person", "person_cut.png"), ("person_white", "person_white.png"), ("person_black", "person_black.png")):
        d[k] = uri(d[k], base) if d.get(k) else (PERSON / f).resolve().as_uri()
    out = Path(OP.resolve(spec["out"])) if spec.get("out") else base
    out.mkdir(parents=True, exist_ok=True)
    name = spec.get("name", "cover")
    from playwright.sync_api import sync_playwright
    from capture import launch_chromium
    files = []
    with sync_playwright() as pw:
        kw = {"headless": True, "args": ["--allow-file-access-from-files", "--hide-scrollbars", "--force-color-profile=srgb", "--no-sandbox"]}
        b = launch_chromium(pw, **kw)
        for s in sizes or spec.get("sizes") or list(SIZES):
            W, H = SIZES[s]
            pg = b.new_page(viewport={"width": W, "height": H})
            pg.add_init_script("window.COVER = " + json.dumps({"template": spec.get("template", "sticker"), "size": s, "data": d}, ensure_ascii=False))
            pg.goto(TPL.resolve().as_uri())
            pg.wait_for_selector("body[data-ready='1']", timeout=30000)
            f = out / f"{name}_{s}.png"
            pg.screenshot(path=str(f), clip={"x": 0, "y": 0, "width": W, "height": H})
            files.append(str(f)); pg.close()
        b.close()
    print(json.dumps({"covers": files}, ensure_ascii=False))
    return files


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--sizes", default="")
    a = ap.parse_args()
    make(a.spec, [x for x in a.sizes.split(",") if x] or None)
