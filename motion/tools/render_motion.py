#!/usr/bin/env python3
"""把一个 motion 版式 + 风格包 + 填充数据，渲染成视频。

用法:
  render_motion.py <版式目录> <风格包.css> <画幅 16x9|9x16|3x4> <数据.json> <输出.mp4> [--bg paper|green|white]

时长由版式自己的 duration() 规则算出（见 meta.yaml 的 duration_rule）。
"""
import json, os, shutil, subprocess, sys, tempfile, argparse, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZES = {"16x9": (1920, 1080), "9x16": (1080, 1920), "3x4": (1080, 1440)}


def _tpl_dir(name):
    """版式目录：用户上传了同名的自定义版式就用它（在配置目录），没有就用程序里的。"""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "workbench")); import od_paths
        return od_paths.template_dir(name)
    except Exception:
        return ROOT / "templates" / name


def duration_for(template: str, data: dict, tdir=None) -> float:
    try:   # 对标拆解 dbs12：给已有版式加的新模式（data["mode"]），命中 版式 + 模式 才用这里的时长
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _gen_bd_dbs12
        _m = _gen_bd_dbs12.MODES.get(template, {}).get(str(data.get("mode") or ""))
        if _m:
            return _m["dur"]({k: json.loads(v) if isinstance(v, str) and v.strip()[:1] in ("[", "{") else v for k, v in data.items()})
    except ImportError:
        pass
    if template in ("lesson-board", "transfer-board", "evidence-focus"):
        rows = data.get("items", [])
        return max(5, 1.6 * len(json.loads(rows) if isinstance(rows,str) else rows) + 1.0)
    if template == "workflow-flow":
        nodes = data["nodes"] if isinstance(data["nodes"], list) else json.loads(data["nodes"])
        return round(1.2 + len(nodes) * 1.0 + 0.2 + 0.6 + 1.2, 2)
    if template == "vertical-frame":
        return float(data.get("duration", 2.0))             # 只渲染入场动画，之后用静帧
    if template == "screen-annotate":
        return float(data["duration"])                      # 跟随录屏时长
    L = lambda v: v if isinstance(v, (list, dict)) else json.loads(v)
    if template == "numbered-list":
        n = len(L(data["items"])); hi = int(data.get("highlight", 0) or 0)
        return round(1.3 + n * 0.9 + (0.9 if hi else 0) + 1.8, 2)
        
    if template == "compare-card":
        nl, nr = len(L(data["left"]).get("points", [])), len(L(data["right"]).get("points", []))
        return round(1.3 + 0.6 + nl * 0.45 + 0.6 + 0.6 + nr * 0.45 + (0.8 if data.get("winner") else 0) + (0.8 if data.get("verdict") else 0) + 1.8, 2)
    if template == "quote-card":
        q = data.get("quote", ""); lines = max(1, -(-len(q) // 10))
        return round(0.95 + lines * 0.45 + len(L(data.get("marks", "[]"))) * 0.35 + 0.6 + 3.0, 2)
    if template == "definition-card":
        return round(2.3 + len(L(data.get("marks", "[]"))) * 0.35 + (0.6 if data.get("example") else 0) + 3.0, 2)
    if template == "framework":
        n = len(L(data["items"])); base = 1.9 if data.get("mode") == "quadrant" else 1.3
        return round(base + n * 0.8 + (0.8 if int(data.get("highlight", 0) or 0) else 0) + 2.2, 2)
    if template == "timeline":
        n = len(L(data["events"]))
        return round(1.5 + n * 0.8 + (0.8 if int(data.get("highlight", 0) or 0) else 0) + 2.0, 2)
    if template == "data-bar":
        if data.get("mode") == "big": return 5.5
        return round(1.3 + len(L(data["bars"])) * 0.55 + 0.6 + 2.2, 2)
    if template == "tool-card":
        return round(2.8 + len(L(data.get("features", "[]"))) * 0.45 + 2.8, 2)
    if template == "news-headline":
        return round(2.5 + len(L(data.get("points", "[]"))) * 0.45 + 3.0, 2)
    if template == "recap":
        return round(1.6 + len(L(data["items"])) * 0.7 + (2.2 if data.get("cta") else 0.6) + 1.2, 2)
    if template == "series-open":
        return round(0.6 + len(L(data.get("tools", "[]"))) * 0.35 + 2.4, 2)
    if template == "chapter-bar":
        return 1.0
    if template == "guide-card":
        return round(0.55 + float(data.get("hold", 3)) + 0.5, 2)
    if template == "pain-solution":
        sol = L(data.get("solution", "{}"))
        return round(1.8 + len(L(data["pains"])) * 0.7 + 0.9 + len(sol.get("points", [])) * 0.4 + 2.5, 2)
    if template == "brand-outro":
        return 3.0
    try:   # 第四批起：时长公式和版式定义写在一起
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _gen_batch4, _gen_batch5, _gen_batch6, _gen_batch7, _gen_batch8, _gen_batch9, _gen_batch10, _gen_batch11, _gen_batch12, _gen_batch13, _gen_batch14, _gen_batch15, _gen_batch16, _gen_batch17, _gen_batch18, _gen_batch19, _gen_batch20, _gen_batch21, _gen_bd_dbs10, _gen_bd_dbs13, _gen_bd_dbs15, _gen_bo
        for G in (_gen_batch4, _gen_batch5, _gen_batch6, _gen_batch7, _gen_batch8, _gen_batch9, _gen_batch10, _gen_batch11, _gen_batch12, _gen_batch13, _gen_batch14, _gen_batch15, _gen_batch16, _gen_batch17, _gen_batch18, _gen_batch19, _gen_batch20, _gen_batch21, _gen_bd_dbs10, _gen_bd_dbs13, _gen_bd_dbs15, _gen_bo):
            if template in G.L:
                D = {k: L(v) if isinstance(v, str) and v.strip()[:1] and v.strip()[:1] in "[{" else v for k, v in data.items()}
                return G.L[template]["dur"](D)
    except ImportError:
        pass
    # 上面没列到的（用户上传的自定义版式）：数据里给了时长就用，再看模板 meta.json 里写的，都没有就按 5 秒
    if data.get("duration") not in (None, ""):
        try:
            return round(max(1.0, min(60.0, float(data["duration"]))), 2)
        except (TypeError, ValueError):
            pass
    tdir = pathlib.Path(tdir) if tdir else _tpl_dir(template)
    mf = tdir / "meta.json"
    if mf.exists():
        try:
            meta = json.loads(mf.read_text(encoding="utf-8"))
            if meta.get("duration") not in (None, ""):
                return round(max(1.0, min(60.0, float(meta["duration"]))), 2)
        except Exception:
            pass
    if (tdir / "template.html").exists():
        return 5.0
    raise ValueError(f"unknown template {template}")


def _normalize_html_assets(html: str) -> str:
    import re
    html = re.sub(r'((?:src|href)=["\'])(?:\.\./_shared/|\./)(base\.css|style\.css|ink\.js|vars\.js|gsap\.min\.js)(["\'])', r'\1\2\3', html, flags=re.I)
    html = re.sub(r'(src=["\'])(?:[^"\']*/)?gsap(?:\.min)?\.js(?:\?[^"\']*)?(["\'])', r'\1gsap.min.js\2', html, flags=re.I)
    if not re.search(r'src=["\']gsap\.min\.js["\']', html, flags=re.I):
        tag = '<script src="gsap.min.js"></script>\n'
        if re.search(r'<script\b', html, flags=re.I):
            html = re.sub(r'(<script\b)', tag + r'\1', html, count=1, flags=re.I)
        elif re.search(r'</head>', html, flags=re.I):
            html = re.sub(r'(</head>)', tag + r'\1', html, count=1, flags=re.I)
        elif re.search(r'</body>', html, flags=re.I):
            html = re.sub(r'(</body>)', tag + r'\1', html, count=1, flags=re.I)
        else:
            html = tag + html
    return html


def page_html(html, data, duration):
    shared = ROOT / "templates/_shared"
    span = data.get("_page_seconds", duration)
    if type(span) not in (int, float) or not 0 < span < float("inf"):
        raise ValueError("讲解页时长无效")
    if "<!--OD_BOARD-->" in html:
        html = html.replace("<!--OD_BOARD-->", (shared/"lesson.html").read_text(encoding="utf-8"))
    elif data.get("_page_seconds"):
        if data.get("_shot_cues"):
            timing = (shared/"shot-cues.js").read_text(encoding="utf-8")
            html = html.replace("</body>", "<script>"+timing+"</script></body>")
        js = (shared/"page-window.js").read_text(encoding="utf-8")
        html = html.replace("</body>", "<script>"+js+"</script></body>")
    return html.replace("__DUR__", str(span)).replace("__SHOT_DURATION__",str(duration))


# 这些版式按素材坐标、画面边缘或整屏转场设计，必须使用原始画布。
FULL_CANVAS = frozenset({
    "screen-annotate", "vertical-frame", "chapter-bar", "side-tags",
    "name-plaque", "ab-split", "color-wipe", "iris-mode", "dot-bridge", "agenda-flash",
})


def template_source(tdir):
    """Resolve the bundled components for both the gallery and the renderer."""
    source = (tdir / "template.html").read_text(encoding="utf-8")
    if (tdir.name.startswith("effects-viz-gallery--") and
            tdir.resolve().parent == (ROOT / "templates").resolve()):
        runtime_path = ROOT / "templates/_shared/viz-gallery.js"
        if "<!--OD_VIZ_GALLERY-->" in source:
            bundle = runtime_path.read_text(encoding="utf-8")
            source = source.replace("<!--OD_VIZ_GALLERY-->", "<script>" + bundle + "</script>")
    if ("<!--OD_REMOCN_NATIVE-->" in source and
            tdir.resolve().parent == (ROOT / "templates").resolve()):
        bundle = (tdir / "runtime.js").read_text(encoding="utf-8")
        source = source.replace("<!--OD_REMOCN_NATIVE-->", "<script>" + bundle + "</script>")
    if ("<!--OD_EFFECTS_NATIVE-->" in source and
            tdir.resolve().parent == (ROOT / "templates").resolve()):
        bundle = (ROOT / "templates/_shared/effects-native.js").read_text(encoding="utf-8")
        source = source.replace("<!--OD_EFFECTS_NATIVE-->", "<script>" + bundle + "</script>")
    return source


def composition_html(tdir, aspect, width, height, data, duration):
    """缩略图、详情和逐帧渲染使用同一套坐标。只改变内置版式的内容区域。"""
    source = template_source(tdir)
    runtime=(ROOT/"templates/_shared/movement.js").read_text(encoding="utf-8")
    html = page_html(source, data, duration).replace("</head>","<script>"+runtime+"</script></head>",1)
    native = tdir.resolve().parent == (ROOT / "templates").resolve()
    content_height = height
    if (aspect == "9x16" and native and tdir.name not in FULL_CANVAS
            and not tdir.name.startswith("remocn-shader-") and not data.get("_rail")
            and 'data-height="__H__"' in html):
        # 保留根节点的真实输出高度，模板内部使用与 3:4 卡片相同的布局高度。
        content_height = SIZES["3x4"][1]
        # 主体中心放在画面高度的 45%，下方留给字幕和平台控件。
        # Keep the entire 3:4 artwork above the first line of narration.
        scale = .8 if data.get("_caption_safe") else 1
        top = round(height * .05) if scale<1 else round(height * .45 - content_height / 2)
        bottom = height - content_height - top
        html = html.replace('data-height="__H__"',
                            f'data-height="{height}" data-core-height="{content_height}"', 1)
        stage = f"""<style>
#root[data-core-height] {{
  height: {height}px; --od-core-scale: {scale}; --od-core-top: {top}px; --od-core-bottom: {bottom}px;
}}
#root[data-core-height] > :is(#ink, #layer, .lesson-stage) {{
  position: absolute; inset: var(--od-core-top) 0 var(--od-core-bottom);
  transform-origin: center top; scale: var(--od-core-scale);
}}
</style>"""
        html = html.replace("</head>", stage + "</head>", 1)
    html = _normalize_html_assets(html.replace("__W__", str(width)).replace("__H__", str(content_height)))
    if data.get("_shot_cues") and not data.get("_page_seconds"):
        timing = (ROOT / "templates/_shared/shot-cues.js").read_text(encoding="utf-8")
        html = html.replace("</body>", "<script>" + timing + "</script></body>")
    if data.get("_object_events") and native:
        events=(ROOT/"templates/_shared/object-events.js").read_text(encoding="utf-8")
        if tdir.name in ("timeline","evidence-timeline","workflow-flow","phrase-gloss","compare-card"):
            html=html.replace("</body>","<script>"+events.replace("__OBJECT_LAYOUT__",tdir.name)+"</script></body>")
    return html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template_dir"); ap.add_argument("style_css"); ap.add_argument("aspect")
    ap.add_argument("data_json"); ap.add_argument("out")
    ap.add_argument("--bg", default=None, help="覆盖数据里的 bg；不传则用数据里的值，再没有就 paper")
    ap.add_argument("--quality", default="delivery")
    ap.add_argument("--preset", default="", help="圈注样式预设（screen-annotate），覆盖数据里的 preset")
    ap.add_argument("--engine", default="capture", choices=["capture"],
                    help="自带 Playwright 逐帧渲染器")
    ap.add_argument("--snapshot", default="", help="只截图：逗号分隔的秒数，输出到 out 目录")
    a = ap.parse_args()

    tdir = pathlib.Path(a.template_dir); name = tdir.name
    data = json.loads(pathlib.Path(a.data_json).read_text(encoding="utf-8"))
    W, H = tuple(data["canvas"]) if a.aspect == "data" else SIZES[a.aspect]   # "data"：画布尺寸取自数据（如跟随录屏）
    _raw_bg = str(a.bg or data.get("bg") or "paper").strip()
    data["bg"] = _raw_bg if _raw_bg in ("paper", "green", "white", "transparent") else "paper"   # 底色只有这三种，别的值（导演稿里写错的）当纸白
    if a.preset:
        data["preset"] = a.preset
    for k, v in list(data.items()):   # 列表 / 对象统一写成 JSON 字符串（版式里按字符串读）；canvas 留给量尺寸用
        if k != "canvas" and isinstance(v, (list, dict)):
            data[k] = json.dumps(v, ensure_ascii=False)
    if "highlight" in data:
        data["highlight"] = str(data["highlight"])
    for k in ("highlight", "current", "hold"):
        if k in data: data[k] = str(data[k])
    dur = duration_for(name, data, tdir=tdir)
    span = data.pop("_shot_seconds", None)
    if isinstance(span, (float, int)) and 0 < span < float("inf"):
        dur = max(.5, span)

    work = pathlib.Path(tempfile.mkdtemp(prefix=f"mo-{name}-"))
    html = composition_html(tdir, a.aspect, W, H, data, dur)
    (work / "index.html").write_text(html, encoding="utf-8")
    shutil.copy(ROOT / "vendor/gsap.min.js", work / "gsap.min.js")
    shutil.copytree(ROOT / "vendor/fonts", work / "fonts")
    shutil.copy(a.style_css, work / "style.css")
    for f in ("ink.js", "base.css"):
        shutil.copy(ROOT / "templates/_shared" / f, work / f)
    vf = work / "vars.json"; vf.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    (work / "vars.js").write_text("window.__OC_VARS = " + json.dumps(data, ensure_ascii=False) + ";", encoding="utf-8")
    copy_extras(tdir, work)

    out = pathlib.Path(a.out).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    cap = [sys.executable, str(ROOT / "tools/capture.py"), str(work / "index.html"), str(out),
           "--width", str(W), "--height", str(H), "--duration", str(dur)]
    if data["bg"] == "transparent":
        cap += ["--transparent"]
    if a.snapshot:
        cap += ["--snapshot", a.snapshot]
    else:
        cap += ["--fps", "30", "--crf", "14", "--samples",str(data.get("_samples",1))]
    r = subprocess.run(cap, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:]); sys.exit(1)
    if a.snapshot:
        print(r.stdout.strip().splitlines()[-1]); return
    print(json.dumps({"out": str(out), "duration": dur, "size": [W, H], "work": str(work)}, ensure_ascii=False))


def copy_extras(tdir, work):
    """自定义版式自带的图片、脚本等原样拷进页面目录（内置版式没有这类文件；哪些算「自带」见 od_paths.PAGE_FILES）。"""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "workbench")); import od_paths
    except Exception:
        return
    for f in od_paths.template_extra_files(tdir):
        dst = pathlib.Path(work) / f.relative_to(tdir)
        if dst.exists(): continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)


def build_page(template_dir, style_css, aspect, data, workdir=None, *, asset_prefix=None):
    """给工作台用：生成可在浏览器里直接打开的版式页面（不渲染视频），返回 (index.html 路径, 时长)。"""
    tdir = pathlib.Path(template_dir); name = tdir.name
    data = dict(data)
    W, H = tuple(data["canvas"]) if aspect == "data" else SIZES[aspect]
    _raw_bg = str(data.get("bg") or "paper").strip()
    data["bg"] = _raw_bg if _raw_bg in ("paper", "green", "white", "transparent") else "paper"
    for k, v in list(data.items()):
        if k != "canvas" and isinstance(v, (list, dict)):
            data[k] = json.dumps(v, ensure_ascii=False)
        elif isinstance(v, (int, float)) and k in ("highlight", "current", "hold"):
            data[k] = str(v)
    dur = duration_for(name, data, tdir=tdir)
    span = data.pop("_shot_seconds", None)
    if isinstance(span, (float, int)) and 0 < span < float("inf"):
        dur = max(.5, span)
    work = pathlib.Path(workdir) if workdir else pathlib.Path(tempfile.mkdtemp(prefix=f"mo-{name}-"))
    work.mkdir(parents=True, exist_ok=True)
    html = composition_html(tdir, aspect, W, H, data, dur)
    if asset_prefix:
        import re
        html = re.sub(r"""((?:src|href)\s*=\s*["'])(?:\./)?(fonts/|gsap\.min\.js|base\.css|ink\.js)""",
                      lambda m: m[1] + asset_prefix + m[2], html, flags=re.I)
    else:
        shutil.copy(ROOT / "vendor/gsap.min.js", work / "gsap.min.js")
        if not (work / "fonts").exists():
            shutil.copytree(ROOT / "vendor/fonts", work / "fonts")
        for f in ("ink.js", "base.css"):
            shutil.copy(ROOT / "templates/_shared" / f, work / f)
    (work / "index.html").write_text(html, encoding="utf-8")
    shutil.copy(style_css, work / "style.css")
    (work / "vars.js").write_text("window.__OC_VARS = " + json.dumps(data, ensure_ascii=False) + ";", encoding="utf-8")
    copy_extras(tdir, work)
    return work / "index.html", dur, (W, H)


if __name__ == "__main__":
    main()
