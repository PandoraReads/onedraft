#!/usr/bin/env python3
"""把应用里的 Motion 版式发布成网站「动效库」的静态文件（docs/motion/）。

只读应用端的 motion/（版式、风格包、字体、GSAP），产出：
  assets/            预览用的共享资产（gsap、字体、风格包、_shared）
  t/<name>/          每个版式的实时预览页（占位符替换成真实画布尺寸，浏览器直接跑 GSAP 时间线）
  packs/<name>.zip   可在工作台「素材库 → Motion 版式 → 自定义上传」导入的模板包
  catalog.json       动效库页面的数据（名称、风格、用途、变量、时长）

用法：在仓库根目录跑  python3 docs/motion/build.py [--only name1,name2]
只用标准库；时长公式直接复用应用端的 motion/tools/render_motion.py。
"""
import argparse, json, re, shutil, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent          # docs/motion/
ROOT = HERE.parents[1]                          # 仓库根目录
TPL_DIR = ROOT / "motion/templates"
DEFAULT_STYLE = "neo-brutal"
SLOT_ZH = {"open": "开场", "body": "主体", "turn": "转场", "end": "片尾", "over": "叠层", "full": "全屏", "overlay": "叠加"}

PACK_README = """OneDraft Motion 版式模板包
==========================

导入方式（二选一）：
1. 打开 OneDraft 工作台 → 素材库 → Motion 版式 → 「⬆ 自定义上传」，选择本压缩包（.zip）。
2. 或把包里的 template.html 单独上传。

包内结构：
- template.html    版式本体（占位符 __W__ / __H__ / __DUR__ 由工作台渲染时替换）
- meta.json        名称、时长、风格、用途（供素材库筛选和 AI 选版式）
- examples/demo.json  预览示例数据

注意：如果你的 OneDraft 已经内置了同名版式，导入会提示「不能覆盖」——直接用内置的即可，
这份包只在你的版本还没有它（或想拿去二改）时才需要。
"""


def load_duration():
    sys.path.insert(0, str(ROOT / "motion/tools"))
    import render_motion
    return render_motion.duration_for


def demo_data(entry):
    out = {}
    for v in entry.get("vars") or []:
        if isinstance(v, dict) and v.get("id"):
            out[v["id"]] = v.get("default", "")
    if entry.get("name") == "screen-annotate":
        cue = {"type": "circle", "x": 470, "y": 390, "w": 355, "h": 245,
               "in": 0.25, "out": 4.8, "label": "录屏圈注示例", "lx": 1040, "ly": 375}
        return {**out, "duration": 5, "annotations": json.dumps([cue], ensure_ascii=False)}
    return out


def standalone_template(name):
    # 下载包在旧版客户端也需要讲解页的脚本和样式。
    from render_motion import template_source
    html = template_source(TPL_DIR / name)
    if "<!--OD_BOARD-->" in html:
        shared = (TPL_DIR / "_shared/lesson.html").read_text(encoding="utf-8")
        return html.replace("<!--OD_BOARD-->", shared).replace("__SHOT_DURATION__", "__DUR__")
    return html


def read_preview_html(name, style, dur):
    html = standalone_template(name)
    W, H, DUR = 1920, 1080, dur
    html = html.replace('href="fonts/', 'href="/motion/assets/fonts/')
    html = html.replace('src="gsap.min.js"', 'src="/motion/assets/gsap.min.js"')
    html = html.replace('src="vars.js"', f'src="/motion/t/{name}/vars.js"')
    html = html.replace('src="ink.js"', 'src="/motion/assets/ink.js"')
    html = html.replace('href="base.css"', 'href="/motion/assets/base.css"')
    html = html.replace('href="style.css"', f'href="/motion/assets/styles/{style}.css" id="od-style"')
    html = html.replace("__W__", str(W)).replace("__H__", str(H)).replace("__DUR__", str(DUR))
    return html


def copy_extras(name, dst):
    """版式目录里 template.html / examples 之外的文件（如自带图片、JSON）原样拷进预览页目录。"""
    tdir = TPL_DIR / name
    for f in sorted(tdir.rglob("*")):
        if not f.is_file() or f.is_symlink():
            continue
        rel = f.relative_to(tdir)
        if rel.parts[0] in ("template.html", "examples", "runtime.js") or rel.as_posix() in ("meta.yaml", "meta.json"):
            continue
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out)


def build_pack(name, entry, dur, data):
    import io
    from motion_export import attributions
    bio = io.BytesIO()
    class Pack(zipfile.ZipFile):
        def writestr(self, name, data):
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            super().writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)

    with Pack(bio, "w") as zf:
        zf.writestr(f"{name}/template.html", standalone_template(name))
        meta = {"id": name, "label": entry.get("label") or name, "duration": dur,
                "tone": entry.get("tone", ""), "intents": entry.get("intents") or [],
                "slot": SLOT_ZH.get(entry.get("slot", ""), "主体"),
                "when": entry.get("when", ""), "example": entry.get("example", "")}
        local = TPL_DIR / name / "meta.json"
        if local.is_file():
            meta = {**json.loads(local.read_text(encoding="utf-8")), **meta}
        zf.writestr(f"{name}/meta.json", json.dumps(meta, ensure_ascii=False, indent=2))
        zf.writestr(f"{name}/examples/demo.json", json.dumps({**data, "duration": dur}, ensure_ascii=False, indent=2))
        zf.writestr(f"{name}/README.txt", PACK_README)
        tdir = TPL_DIR / name
        source = (tdir / "template.html").read_text(encoding="utf-8")
        for label, path in attributions(tdir, source).items():
            zf.writestr(f"{name}/{label}", path.read_bytes())
        for f in sorted(tdir.rglob("*")):
            if not f.is_file() or f.is_symlink():
                continue
            rel = f.relative_to(tdir)
            if rel.parts[0] in ("template.html", "examples", "runtime.js") or rel.as_posix() in ("meta.yaml", "meta.json"):
                continue
            zf.writestr(f"{name}/{rel.as_posix()}", f.read_bytes())
    return bio.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="只构建这些版式（逗号分隔），用于调试")
    a = ap.parse_args()
    only = [x.strip() for x in a.only.split(",") if x.strip()]

    cat = json.loads((ROOT / "motion/catalog/layouts.json").read_text(encoding="utf-8"))
    layouts = cat["layouts"]
    sys.path.insert(0, str(ROOT / "workbench"))
    dur_for = load_duration()

    # 产出目录先清空再重建，避免旧版式残留
    for d in ("assets", "t", "packs"):
        p = HERE / d
        if p.exists():
            shutil.rmtree(p)
    (HERE / "assets/styles").mkdir(parents=True)

    # 共享资产：gsap、字体、_shared、风格包
    shutil.copy2(ROOT / "motion/vendor/gsap.min.js", HERE / "assets/gsap.min.js")
    shutil.copytree(ROOT / "motion/vendor/fonts", HERE / "assets/fonts")
    for f in ("ink.js", "base.css"):
        shutil.copy2(ROOT / "motion/templates/_shared" / f, HERE / "assets" / f)
    n_styles = 0
    for css in sorted((ROOT / "motion/styles").glob("*.css")):
        shutil.copy2(css, HERE / "assets/styles" / css.name)
        n_styles += 1

    out, missing = [], []
    for entry in layouts:
        name = entry.get("name")
        if not name or (only and name not in only):
            continue
        tdir = TPL_DIR / name / "template.html"
        if not tdir.is_file():
            missing.append(name)
            continue
        data = demo_data(entry)
        try:
            dur = dur_for(name, dict(data))
        except Exception as e:
            print(f"  ! {name} 时长计算失败（按 5s）：{e}")
            dur = 5.0
        pv = HERE / "t" / name
        pv.mkdir(parents=True, exist_ok=True)
        (pv / "index.html").write_text(read_preview_html(name, DEFAULT_STYLE, dur), encoding="utf-8")
        (pv / "vars.js").write_text("window.__OC_VARS = " + json.dumps(data, ensure_ascii=False) + ";", encoding="utf-8")
        copy_extras(name, pv)
        (HERE / "packs").mkdir(exist_ok=True)
        (HERE / "packs" / f"{name}.zip").write_bytes(build_pack(name, entry, dur, data))
        out.append({"name": name, "label": entry.get("label") or name,
                    "tone": entry.get("tone", ""), "slot": SLOT_ZH.get(entry.get("slot", ""), "主体"),
                    "intents": entry.get("intents") or [], "intent_names": entry.get("intent_names") or [],
                    "when": entry.get("when", ""), "example": entry.get("example", ""),
                    "duration": dur,
                    "vars": [{"id": v.get("id"), "label": v.get("label", ""), "default": v.get("default", "")}
                             for v in entry.get("vars") or [] if isinstance(v, dict) and v.get("id")]})

    stamp = __import__("time").strftime("%Y-%m-%d")
    (HERE / "catalog.json").write_text(
        json.dumps({"generated": stamp, "default_style": DEFAULT_STYLE,
                    "style_packs": cat.get("styles") or [],
                    "intents": cat.get("intents") or [],
                    "count": len(out), "layouts": out}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"动效库构建完成：{len(out)} 套版式 · {n_styles} 个风格包 · 目录 catalog.json · 打包 {len(out)} 个 zip")
    if missing:
        print("目录里有但缺 template.html 的条目：", ", ".join(missing))


if __name__ == "__main__":
    main()
