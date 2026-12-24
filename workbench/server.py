#!/usr/bin/env python3
"""OneDraft 剪辑工作台 · 本地服务（只监听本机 127.0.0.1）。
启动：python3 onedraft.py serve（打开工作台），或 python3 workbench/server.py；应用版由 desktop/launcher.py 启动
浏览器打开 http://127.0.0.1:8766
"""
import hashlib, html, io, json, time, mimetypes, os, re, shutil, subprocess, sys, threading, urllib.parse, urllib.request, webbrowser, zipfile
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import od_paths as OP
ROOT = OP.CODE_ROOT   # 只读程序资源根目录（engine/、motion/、workbench/）
OP.ensure_dirs()
sys.path.insert(0, str(ROOT / "engine")); sys.path.insert(0, str(ROOT / "motion" / "tools"))
import pipeline as P
import drafts as D
import review as RV
import collect as CL
import monitor as MON
import wbsync as WBS   # 可选：检测到本机有 WorkBuddy 素材库时才启动同步
import flows as FLW   # 12-10 首页流水线
import media as MD   # 12-11 素材站 B-roll + 配音设置
import accounts as ACC   # 12-10 账号绑定（创作者后台）
import ai as AI, jobs as JOBS, writer as WR, analyst as AN   # 12-10 工作台内置 AI：写稿、拆解、检测
import examples as EX   # 示例内容：首次启动载入示范项目 / 草稿 / 对标条目
import paths as OCP
from render_motion import build_page, duration_for

PORT = int(os.environ.get("OC_PORT", "8766"))
WEB = HERE / "web"
PREVIEW = OP.WORK / "layout_preview"


def jl(f, d=None):
    try: return json.load(open(f, encoding="utf-8"))
    except Exception: return d


# ---------------- 首页拖入的文稿文件：读出正文给输入框（全部标准库，不装新依赖） ----------------
HOME_FILE_MAX = 10 << 20   # 大小上限
HOME_TEXT_LIMIT = 12000    # 提取出的正文截断，防止撑爆 AI 的输入


class _HTMLText(HTMLParser):
    """html → 纯文本：跳过 script/style/head，块级标签换成行，只留文章内容。"""
    SKIP = {"script", "style", "noscript", "head", "svg"}
    BREAK = {"p", "br", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "blockquote", "pre"}

    def __init__(self):
        super().__init__(convert_charrefs=True); self.out = []; self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP: self.skip += 1
        elif tag in self.BREAK: self.out.append("\n")
    def handle_endtag(self, tag):
        if tag in self.SKIP: self.skip = max(0, self.skip - 1)
        elif tag in self.BREAK: self.out.append("\n")
    def handle_data(self, d):
        if not self.skip: self.out.append(d)


def home_file_text(name, data):
    """txt / md 直读；html 提取正文（不把源码塞给 AI）；docx 解 word/document.xml。超限/不认识的类型抛 ValueError。"""
    ext = Path(name).suffix.lower()
    if len(data) > HOME_FILE_MAX: raise ValueError("文件超过 10MB")
    if ext in (".txt", ".md", ".markdown", ".srt", ".vtt", ".csv", ".json", ".log"):
        try: text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            try: text = data.decode("gbk")
            except UnicodeDecodeError: text = data.decode("utf-8", "replace")
    elif ext in (".html", ".htm"):
        p = _HTMLText(); p.feed(data.decode("utf-8", "replace")); p.close()
        text = "".join(p.out)
    elif ext == ".docx":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z: xml = z.read("word/document.xml").decode("utf-8", "replace")
        except Exception as e: raise ValueError(f"docx 打不开（{str(e)[:60]}）")
        text = "\n".join("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", seg)) for seg in xml.split("</w:p>"))
        text = html.unescape(text)
    else:
        raise ValueError("支持的类型：txt / md / html / docx / srt / csv / json（pdf 暂不支持，先转成文字再拖进来）")
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(l.rstrip() for l in text.splitlines())).strip()
    return text[:HOME_TEXT_LIMIT] + ("…（太长，已截断）" if len(text) > HOME_TEXT_LIMIT else "")


def layout_vars(name):
    html = (ROOT / "motion/templates" / name / "template.html").read_text(encoding="utf-8")
    m = re.search(r"data-composition-variables='(.*?)'>", html, re.S)
    try: return json.loads(m.group(1).replace("&#39;", "'")) if m else []
    except Exception: return []


SEMANTIC = {"workflow-flow": "流程", "screen-annotate": "录屏圈注", "vertical-frame": "竖版装饰框", "numbered-list": "编号清单",
            "compare-card": "对比", "quote-card": "金句", "definition-card": "定义", "framework": "框架图", "timeline": "时间线",
            "data-bar": "数据", "tool-card": "工具卡", "news-headline": "新闻标题", "recap": "回顾总结", "series-open": "系列开场",
            "chapter-bar": "章节条", "guide-card": "导流小卡", "pain-solution": "痛点→方案", "brand-outro": "品牌片尾",
            "terminal": "终端打字", "assembly-steps": "组装步骤", "route-map": "路线图", "receipt": "小票清单", "exploded": "拆解图",
            "split-flap": "翻牌揭晓", "detective-board": "线索板", "option-wall": "多方案对比", "quest-list": "任务清单",
            "breaking-news": "突发新闻", "museum-exhibit": "展品陈列", "pictogram-beats": "图标卡点", "isometric-stack": "层级堆叠", "before-after": "前后对比",
            "data-story": "折线趋势", "trailer": "下期预告", "mood-forecast": "天气预报", "scoreboard": "比分牌", "comic-panels": "漫画分格", "proof-steps": "逻辑推导",
            "chat-thread": "聊天对话", "notif-stack": "通知轰炸", "ui-morph": "界面变形", "recipe": "配方", "kinetic-quote": "金句搭建", "funnel": "漏斗筛选",
            "browser-demo": "浏览器演示", "sketch-to-real": "草图到成品", "xray-reveal": "透视揭秘", "hero-stat": "大数字", "frame-break": "冲出画框",
            "station-path": "站点路线", "ab-split": "双屏对比", "score-gauge": "分数仪表盘",
            "camera-journey": "一镜到底", "tape-title": "胶带大字", "color-wipe": "色块转场",
            "agenda-flash": "目录快闪", "side-tags": "侧边关键词",
            "venn": "维恩图", "quadrant": "四象限矩阵", "logic-tree": "逻辑树", "cycle": "循环图", "fishbone": "鱼骨图", "radar": "雷达图",
            "spy-titles": "间谍片头", "text-flash-cuts": "文字闪切", "game-show": "节奏综艺", "caption-news": "字幕新闻", "news-package": "电视新闻包装", "newsreel": "老电影字幕卡", "kino-montage": "构成主义蒙太奇", "city-symphony": "节拍网格", "countdown": "倒计时分屏",
            "pen-plotter": "绘图仪画曲线", "one-line": "一笔画", "desktop-flythrough": "应用间穿梭", "living-screencast": "小人演示操作", "security-xray": "安检扫描", "thermal-camera": "热成像找热点", "teardown": "分层拆开", "precise-mechanism": "齿轮联动", "assembly-line": "流水线加工", "instruction-manual": "说明书步骤",
            "transit-map": "线路图生长", "map-explainer": "层层放大", "satellite-briefing": "卫星前后对比", "lidar-survey": "点云扫描", "data-stripes": "色条数据", "data-blocks": "方块堆数据", "spreadsheet": "表格动画", "pictogram-count": "符号阵列计数", "flow-field": "流线汇聚", "agent-sim": "小人模拟",
            "archive-lighttable": "放大镜核对", "briefing-board": "方案逐项过检", "radar-scan": "雷达扫描", "evidence-timeline": "多源证据", "telestrator": "战术板画线", "cutaway": "剖开看内部", "iso-journey": "等距旅程", "long-pan": "长镜头横移", "microgame": "闯关快闪",
            "frame-question": "取景框问题", "term-chain": "概念换算卡", "prompt-form": "提示词表单", "multi-cursor": "多光标协作", "dual-stat": "双数字", "collage-title": "剪报字母", "anime-dash": "速度线冲刺", "boil-list": "抖动手绘清单", "sticker-swap": "贴纸换主", "variety-pop": "综艺花字", "pastel-picks": "种草卡片", "manga-moment": "漫画分镜", "retro-lesson": "老科普小课堂", "rubber-sign": "弹跳小人举牌", "portal-worlds": "传送门穿越", "sticker-slap": "贴纸拍上来", "brick-stack": "积木搭起来", "glass-hero": "玻璃产品展示", "iso-crowd": "等距小人场景", "popup-book": "立体书翻开", "soft-icons": "柔和 3D 图标", "tilt-shift": "移轴微缩", "pixel-quest": "像素闯关", "aurora-quote": "极光金句", "firefly-text": "萤火聚字", "liquid-morph": "液态变形", "synthwave-title": "合成波片头", "gilded-initial": "金箔首字", "ink-bloom": "水墨晕开", "origami-fold": "折纸成形", "shadow-play": "皮影戏幕", "stained-window": "彩窗点亮", "ukiyo-scroll": "卷轴展开", "pencil-hatch": "彩铅排线", "crayon-page": "蜡笔绘本页", "impasto-strokes": "厚涂笔触", "chalk-board": "粉笔板书", "tablet-sketch": "平板速写", "marker-words": "马克笔大字", "math-derive": "公式推导", "sketchnote-map": "视觉笔记", "stick-teacher": "火柴人讲解", "pen-wash": "钢笔淡彩", "whiteboard-flow": "白板讲流程", "pixel-rpg": "像素 RPG 升级", "microscope-zoom": "显微镜下", "scope-wave": "示波器波形", "case-file": "复古案卷", "pop-wall": "波普版画墙", "riso-layers": "三版套印", "travel-poster": "旅行海报", "woodcut-carve": "木刻刻字", "scale-zoom": "尺度漫游", "shape-morph": "形变几何", "silhouette-beat": "剪影律动", "hud-lock": "界面锁定扫描", "dither-print": "点阵逐行打印", "office-helper": "办公小助手", "vhs-tape": "录像带画面", "double-exposure": "双重曝光", "scratch-film": "胶片直刻", "collage-card": "拼贴字幕卡", "ransom-title": "剪报拼字"}
BATCH = {n: 4 for n in ("terminal", "assembly-steps", "route-map", "receipt", "exploded", "split-flap", "detective-board", "option-wall", "quest-list")}
BATCH.update({n: 5 for n in ("breaking-news", "museum-exhibit", "pictogram-beats", "isometric-stack", "before-after", "data-story", "trailer",
                             "mood-forecast", "scoreboard", "comic-panels", "proof-steps")})
BATCH.update({n: 6 for n in ("chat-thread", "notif-stack", "ui-morph", "recipe", "kinetic-quote", "funnel", "browser-demo", "sketch-to-real",
                             "xray-reveal", "hero-stat", "frame-break")})
BATCH.update({n: 7 for n in ("station-path", "ab-split", "score-gauge")})
BATCH.update({n: 8 for n in ("camera-journey", "tape-title", "color-wipe")})
BATCH.update({n: 9 for n in ("agenda-flash", "side-tags")})
BATCH.update({n: 10 for n in ("venn", "quadrant", "logic-tree", "cycle", "fishbone", "radar")})
BATCH.update({n: 11 for n in ("spy-titles", "text-flash-cuts", "game-show", "caption-news", "news-package", "newsreel", "kino-montage", "city-symphony", "countdown")})
BATCH.update({n: 12 for n in ("pen-plotter", "one-line", "desktop-flythrough", "living-screencast", "security-xray", "thermal-camera", "teardown", "precise-mechanism", "assembly-line", "instruction-manual")})
BATCH.update({n: 13 for n in ("transit-map", "map-explainer", "satellite-briefing", "lidar-survey", "data-stripes", "data-blocks", "spreadsheet", "pictogram-count", "flow-field", "agent-sim")})
BATCH.update({n: 14 for n in ("archive-lighttable", "briefing-board", "radar-scan", "evidence-timeline", "telestrator", "cutaway", "iso-journey", "long-pan", "microgame")})
BATCH.update({n: 30 for n in ("frame-question", "dual-stat", "collage-title")})   # 从对标拆解提炼
BATCH.update({"term-chain": 30})   # 对标拆解 dbs13
BATCH.update({n: 30 for n in ("prompt-form", "multi-cursor")})   # 从对标拆解提炼
BATCH.update({n: 15 for n in ("anime-dash", "boil-list", "sticker-swap", "variety-pop", "pastel-picks", "manga-moment", "retro-lesson", "rubber-sign", "portal-worlds", "sticker-slap")})
BATCH.update({n: 16 for n in ("brick-stack", "glass-hero", "iso-crowd", "popup-book", "soft-icons", "tilt-shift", "pixel-quest", "aurora-quote", "firefly-text", "liquid-morph", "synthwave-title")})
BATCH.update({n: 17 for n in ("gilded-initial", "ink-bloom", "origami-fold", "shadow-play", "stained-window", "ukiyo-scroll", "pencil-hatch", "crayon-page", "impasto-strokes")})
BATCH.update({n: 18 for n in ("chalk-board", "tablet-sketch", "marker-words", "math-derive", "sketchnote-map", "stick-teacher", "pen-wash", "whiteboard-flow")})
BATCH.update({n: 19 for n in ("pixel-rpg", "microscope-zoom", "scope-wave", "case-file", "pop-wall", "riso-layers", "travel-poster", "woodcut-carve")})
BATCH.update({n: 20 for n in ("scale-zoom", "shape-morph", "silhouette-beat", "hud-lock", "dither-print", "office-helper", "vhs-tape", "double-exposure", "scratch-film")})
BATCH.update({n: 21 for n in ("collage-card", "ransom-title")})
BATCH.update({n: 31 for n in ('bo-title', 'bo-chapter', 'bo-window', 'bo-evidence', 'bo-branch', 'bo-sticky', 'bo-badge', 'bo-flow', 'bo-compare', 'bo-checklist', 'bo-fan', 'bo-phone', 'bo-timeline', 'bo-cycle', 'bo-quote', 'bo-outro')})
SEMANTIC.update({"bo-title": "BO·片头", "bo-chapter": "BO·章节页", "bo-window": "BO·窗口卡群聊", "bo-evidence": "BO·证据墙", "bo-branch": "BO·分支图", "bo-sticky": "BO·便签批注", "bo-badge": "BO·员工工牌", "bo-flow": "BO·流水线", "bo-compare": "BO·前后对比", "bo-checklist": "BO·清单打勾", "bo-fan": "BO·工具卡扇形", "bo-phone": "BO·手机通知", "bo-timeline": "BO·时间线", "bo-cycle": "BO·循环图", "bo-quote": "BO·金句卡", "bo-outro": "BO·片尾"})
BATCH_NAME = {31: "新增 · BotOffice 风格", 21: "新增 · 拼贴包装", 20: "新增 · 平面屏幕胶片", 19: "新增 · 像素仪器印刷", 18: "新增 · 速写板书", 17: "新增 · 工艺与绘画", 16: "新增 · 立体与发光", 15: "新增 · 卡通动画", 30: "新增 · 对标拆解", 14: "新增 · 调查简报", 13: "新增 · 数据地图", 12: "新增 · 演示讲解", 11: "新增 · 片头包装", 10: "新增 · 讲解图表", 9: "更早新增", 8: "更早新增", 7: "更早新增", 6: "更早新增", 5: "更早新增", 4: "更早新增"}
PREVIEWABLE = lambda n: n not in ("screen-annotate", "vertical-frame")


def library():
    T = ROOT / "motion/templates"
    layouts = []
    for d in sorted(T.iterdir()):
        if d.name.startswith("_") or not (d / "template.html").exists(): continue
        ex = sorted(f.stem for f in (d / "examples").glob("*.json")) if (d / "examples").exists() else []
        layouts.append({"name": d.name, "label": SEMANTIC.get(d.name, d.name), "examples": ex, "vars": layout_vars(d.name), "previewable": PREVIEWABLE(d.name),
                        "batch": BATCH.get(d.name, 1), "batch_name": BATCH_NAME.get(BATCH.get(d.name, 1), "")})
    layouts.sort(key=lambda l: (-l["batch"], l["name"]))   # 新加的排前面
    def _lab(f):
        m_ = re.search(r"风格包：(.+?)\s*\(([\w-]+)\)。?(.*?)(?:\*/|\n)", f.read_text(encoding="utf-8"))
        return (m_.group(1).strip(), m_.group(3).strip()) if m_ else (f.stem, "")
    def _cat(f):
        m_ = re.search(r"分类：\s*(\S+?)\s*\*/", f.read_text(encoding="utf-8"))
        return m_.group(1) if m_ else "其他"
    styles = [{"name": f.stem, "label": _lab(f)[0], "desc": _lab(f)[1], "cat": _cat(f),
               "vars": dict(re.findall(r"(--[\w-]+):\s*([^;]+);", f.read_text(encoding="utf-8")))} for f in sorted((ROOT / "motion/styles").glob("*.css"))]
    fav = (jl(ROOT / "motion/styles/favorites.json", {}) or {}).get("常用", [])
    for s_ in styles: s_["fav"] = s_["name"] in fav
    styles.sort(key=lambda s_: (fav.index(s_["name"]) if s_["name"] in fav else len(fav), s_["name"]))   # 常用排前面
    audio = jl(ROOT / "motion/catalog/jianying_audio_used.json", [])
    lib = {k: jl(OP.library_path(k), []) for k in OP.LIBRARY_KEYS}
    bds = []
    try:
        _cl_bd = CL.by_breakdown()
    except Exception:
        _cl_bd = {}
    _vid = _bd_videos()
    import importlib, recommend as RC_
    RC_ = importlib.reload(RC_)   # 改了 recommend.py 的规则，刷新页面就生效，不用重启
    _conv = RC_.converted_map(OP.DATA_ROOT)
    bd = OP.BREAKDOWN
    _dbs_keys = {MON._post_key(jl(x / "meta.json", {}).get("url", "")) for x in bd.glob("dbs*")} - {""}   # 监控 / 采集推进来的条目拆成 dbsN 后，只显示 dbsN
    for d in sorted(bd.iterdir()) if bd.exists() else []:
        if d.is_dir() and (d / "breakdown.json").exists():
            b = jl(d / "breakdown.json", {}); m = jl(d / "meta.json", {})
            if m.get("merged_into") or (d.name.startswith(("mon-", "col-", "wb-")) and MON._post_key(m.get("url", "")) in _dbs_keys): continue   # 监控条目已经拆成 dbsN：只显示拆好的那条
            bds.append({"id": d.name, "title": (b.get("title") or {}).get("text") or m.get("title"), "source": b.get("source", {}),
                        "cover": f"/files/breakdown/{d.name}/{m.get('cover', 'cover.png')}?v={int(os.path.getmtime(d / m.get('cover', 'cover.png'))) if (d / m.get('cover', 'cover.png')).exists() else 0}", "cover_custom": bool(m.get("cover_original")), "opening_sheet": f"/files/breakdown/{d.name}/opening_sheet.png",
                        "sheets": [f"/files/breakdown/{d.name}/{f.name}" for f in sorted(d.glob('sheet_*.png'))] + [f"/files/breakdown/{d.name}/{f.name}" for f in sorted(d.glob('motion_*.png'))],
                        "takeaways": b.get("takeaways", []), "opening": b.get("opening", {}), "cover_info": b.get("cover", {}), "title_info": b.get("title", {}),
                        "structure": b.get("structure", []), "motion": b.get("motion", []), "topic": b.get("topic_type", ""), "kind": b.get("kind", ""), "monitor": bool(m.get("monitor")), "from_collect": bool(m.get("from_collect")), "note_type": m.get("note_type", ""), "monitored_at": m.get("monitored_at", ""), "queued": m.get("breakdown_queued", ""), "fetching": MON.FETCHING.get(d.name, ""), "dims": [m.get("width"), m.get("height"), m.get("duration")], "report": (f"/files/breakdown/{d.name}/report.html?v={int(os.path.getmtime(d / 'report.html'))}" if (d / "report.html").exists() else ""), "archived": bool(m.get("archived")), "fav": bool(m.get("fav")), "rec": RC_.score(b, m, jl(d / "fit.json"), _conv.get(d.name)), "topics_made": _conv.get(d.name, []), "parsed_text": b.get("parsed_text", ""), "likes_n": (b.get("stats") or {}).get("likes") if isinstance((b.get("stats") or {}).get("likes"), int) else None, "fit": jl(d / "fit.json"), "collect": _cl_bd.get(d.name), "video": _vid.get(d.name), "from_wb": bool(m.get("from_workbuddy")), "wb_report": (f"/files/breakdown/{d.name}/wb_report.html" if (d / "wb_report.html").exists() else ""),
                        "ai_report": (f"/files/breakdown/{d.name}/ai_report.html?v={int(os.path.getmtime(d / 'ai_report.html'))}" if (d / "ai_report.html").exists() else ""), "ai_lead": (b.get("ai_report") or {}).get("lead", ""),
                        "from_link": bool(m.get("from_link")), "deep_ai": b.get("kind") == "deep_ai", "candidates": b.get("candidates") if b.get("kind") == "deep_ai" else None, "library_applied": b.get("library_applied"),
                        "has_comments": (d / "comments").is_dir() and any((d / "comments").iterdir()), "media": _bd_media(b, m, _cl_bd.get(d.name), _vid.get(d.name)),
                        "added": os.path.getmtime(d / "breakdown.json"), "lib_n": sum(1 for k in lib for e in lib[k] if d.name in (e.get("from") if isinstance(e.get("from"), list) else [e.get("from")]))})
    presets = {"looks": jl(preset_path("looks"), {}), "sfx_rules": jl(preset_path("sfx_rules"), {}),
               "vocab": jl(preset_path("vocab"), {})}
    scripts = []
    for f in sorted(OP.SCRIPTS.glob("*/script.json")) if OP.SCRIPTS.exists() else []:
        s = jl(f, {}); scripts.append({"path": str(f.relative_to(OP.DATA_ROOT)), "topic": s.get("topic"), "mode": s.get("mode"), "aspect": s.get("aspect"), "lines": len(s.get("lines", []))})
    return {"brand": CFG_BRAND(), "layouts": layouts, "styles": styles, "audio": audio, "library": lib, "packaging": _pk_list(),
            "breakdowns": bds, "presets": presets, "scripts": scripts, "wbsync": WBS.available()}


def _bd_media(b, m, col, vid):
    """12-09 视频 / 图文：手动标的（meta.media）> 帖子类型 > 有原视频或时长 > 自己拆的看结构；航海资料站导入的没有类型 → unknown。"""
    if m.get("media") in ("video", "image"): return m["media"]   # 手动标的优先
    if vid or m.get("duration") or m.get("video"): return "video"   # 12-10 有原视频就是视频（采集时误标成图文的也以视频为准）
    t = m.get("note_type") or ((col or {}).get("note_type") if isinstance(col, dict) else "")
    if t in ("video",): return "video"
    if t in ("image", "normal"): return "image"
    if b.get("kind") != "imported":
        return "image" if "图文" in json.dumps(b.get("opening", {}), ensure_ascii=False)[:400] else "video"
    return "unknown"


def _bd_videos():
    """拆解编号 → 原视频网址：先看 meta.json 的 video，再看拆解记录（_inbox 里的文件名），文件被挪过就在 _inbox 里按文件名找。"""
    out, inbox = {}, OP.INBOX
    led = (jl(OP.BREAKDOWN / "拆解记录.json", {}) or {}).get("videos", [])
    names = {}
    if inbox.exists():
        for f in inbox.rglob("*"):
            if f.suffix.lower() in (".mp4", ".mov", ".m4v", ".webm") and f.is_file(): names.setdefault(f.name, f)
    for v in led:
        if v.get("id") and v.get("file") and v.get("status") == "已拆":
            f = names.get(Path(v["file"]).name)
            if f: out[v["id"]] = "/files/" + f.relative_to(OP.DATA_ROOT).as_posix()
    for d in [x for x in OP.BREAKDOWN.iterdir() if x.is_dir() and not x.name.startswith(("_", "."))] if OP.BREAKDOWN.exists() else []:
        mv = (jl(d / "meta.json", {}) or {}).get("video")
        if mv:
            f = (OP.DATA_ROOT / mv) if not Path(mv).is_absolute() else Path(mv)
            if not f.exists() and names.get(Path(mv).name): f = names[Path(mv).name]   # 12-10 视频被整理进「已拆」等子文件夹后按文件名找
            if f.exists() and OP.DATA_ROOT in f.resolve().parents: out[d.name] = "/files/" + f.resolve().relative_to(OP.DATA_ROOT).as_posix()
    return out


def preview_page(name, style, aspect, data):
    sig = hashlib.md5(json.dumps([name, style, aspect, data], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
    work = PREVIEW / f"{name}_{sig}"
    css = ROOT / "motion/styles" / f"{style}.css"
    idx, dur, (Wd, Ht) = build_page(ROOT / "motion/templates" / name, str(css), aspect, data, work)
    html = idx.read_text(encoding="utf-8")
    inject = """
<style>html,body{margin:0;overflow:hidden;background:#e9e6df}#root{transform-origin:0 0}</style>
<script>
addEventListener('load',()=>{const r=document.getElementById('root');const fit=()=>{const s=Math.min(innerWidth/r.offsetWidth,innerHeight/r.offsetHeight);r.style.transform=`scale(${s})`;r.style.marginLeft=((innerWidth-r.offsetWidth*s)/2)+'px';r.style.marginTop=((innerHeight-r.offsetHeight*s)/2)+'px'};fit();addEventListener('resize',fit);
document.fonts.ready.then(()=>{const t=window.__timelines.root;t.eventCallback('onComplete',()=>setTimeout(()=>t.restart(),1200));t.play(0);});
addEventListener('message',e=>{const t=window.__timelines.root;if(e.data==='restart')t.restart();if(e.data==='end')t.pause(t.duration());});});
</script>"""
    idx.write_text(html.replace("</body>", inject + "</body>"), encoding="utf-8")
    return f"/files/_work/preview/{idx.relative_to(PREVIEW).as_posix()}", dur


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send_json(self, o, code=200):
        b = json.dumps(o, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}") if n else {}

    def send_file(self, f):
        f = Path(f)
        if not f.exists() or not f.is_file(): return self.send_error(404)
        size = f.stat().st_size; ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
        rng = self.headers.get("Range"); start, end = 0, size - 1
        if rng and rng.startswith("bytes="):
            a, _, b = rng[6:].partition("-"); start = int(a or 0); end = int(b) if b else size - 1
            self.send_response(206); self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith("text/") or ctype.endswith("javascript") else ""))
        self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-cache"); self.end_headers()
        with open(f, "rb") as fh:
            fh.seek(start); left = end - start + 1
            while left > 0:
                chunk = fh.read(min(1 << 20, left))
                if not chunk: break
                try: self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError): return
                left -= len(chunk)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); path = urllib.parse.unquote(u.path); q = dict(urllib.parse.parse_qsl(u.query))
        try:
            if path in ("/", "/index.html"):   # 给 css / js 加版本号，改了文件浏览器一定会重新取
                h = (WEB / "index.html").read_text(encoding="utf-8")
                for f in ("app.css", "app.js", "drafts.css", "drafts.js", "review.css", "review.js", "fit.css", "ai.css", "ai.js", "writer.js", "bdai.js", "home.css", "home.js", "review2.js", "theme.css", "icons.js", "broll.js", "pkgset.js", "setup.js"): h = h.replace(f"/web/{f}\"", f"/web/{f}?v={int((WEB / f).stat().st_mtime)}\"")
                b = h.encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b); return
            if path.startswith("/web/"): return self.send_file(WEB / path[5:])
            if path.startswith("/files/"):
                rel = Path(path[7:])
                if rel.parts[:2] == ("_work", "preview"):
                    preview_root = PREVIEW.resolve()
                    f = (preview_root / Path(*rel.parts[2:])).resolve()
                    if preview_root not in f.parents and f != preview_root: return self.send_error(403)
                else:
                    f = (OP.DATA_ROOT / rel).resolve()
                    if OP.DATA_ROOT not in f.parents and f != OP.DATA_ROOT: return self.send_error(403)
                    if not f.exists() and len(rel.parts) == 3 and rel.parts[0] == "breakdown" and rel.name == "report.html":
                        _bd_report(rel.parts[1])   # 新入库的卡片还没生成过报告：当场补一份，别甩 404
                return self.send_file(f)
            if path.startswith("/music/"):
                return self.send_file(Path(OCP.MUSIC) / Path(path[7:]).name)
            if path == "/api/config":
                c = OP.cfg()
                return self.send_json({
                    "brand_cn": c.get("brand_cn", "剪辑工作台"), "brand_en": c.get("brand_en", "OneDraft"),
                    "user_name": c.get("user_name", ""), "persona": c.get("persona", ""), "brand_handle": c.get("brand_handle", ""),
                    "drafts_dir": OCP.DRAFTS, "models_dir": str(OP.MODELS_DIR),
                    "home": str(Path.home().resolve()),
                    "code_root": str(OP.CODE_ROOT), "data_root": str(OP.DATA_ROOT), "conf_dir": str(OP.CONF_DIR),
                    "is_desktop": OP.IS_FROZEN, "platform": sys.platform,
                    "jianying_installed": any(Path(p).joinpath("JianyingPro.app").exists() for p in ("/Applications", str(Path.home() / "Applications"))),
                    "legacy_config_available": (Path.home() / ".opencut" / "ai_config.json").exists(),
                    "examples_installed": EX.installed(),
                    "about": c.get("about") or {}, "version": app_version(),
                })
            if path == "/api/drafts": return self.send_json(D.list_drafts())
            if path == "/api/review": return self.send_json(RV.review())
            if path == "/api/review/creation": return self.send_json(RV.creation())
            if path == "/api/review/accounts": return self.send_json(RV.accounts())
            if path == "/api/accounts/status": return self.send_json(ACC.status())
            if path == "/api/collect/candidates": return self.send_json(CL.candidates())
            if path == "/api/collect/getnote/status": return self.send_json(CL.getnote_status())
            if path == "/api/monitor": return self.send_json(MON.status())
            if path == "/api/wbsync": return self.send_json(WBS.status())
            # ---- 12-10 AI ----
            if path == "/api/ai/config": return self.send_json(AI.public_config())
            if path == "/api/director/library": return self.send_json(director_library_full())
            if path == "/api/style-options": return self.send_json(style_options())
            if path == "/api/media/config":
                import tts as TT
                return self.send_json({**MD.public_config(), "presets": TT.PRESETS, "sample_text": TT.SAMPLE_TEXT,
                                       "samples": {f.stem: f"/files/_work/voice_samples/{f.name}?v={int(f.stat().st_mtime)}" for f in (OP.WORK / "voice_samples").glob("*.mp3")} if (OP.WORK / "voice_samples").exists() else {}})
            mbr = re.match(r"^/api/projects/([^/]+)/broll$", path)
            if mbr: return self.send_json(P.broll_view(mbr.group(1)))
            if path == "/api/flows": return self.send_json({"flows": FLW.list_flows()})
            if path == "/api/home/board": return self.send_json(FLW.board(int(q.get("limit") or 12)))
            if path == "/api/jobs": return self.send_json({"jobs": JOBS.for_target(q["target"]) if q.get("target") else JOBS.active()})
            mjg = re.match(r"^/api/jobs/(\w+)$", path)
            if mjg: return self.send_json(JOBS.get(mjg.group(1)) or {"error": "没有这个任务"})
            mwr = re.match(r"^/api/drafts/([^/]+)/ai$", path)
            if mwr: return self.send_json(WR.state(mwr.group(1)))
            if path == "/api/monitor/xhs-check": return self.send_json(MON.xhs_check())
            if path == "/api/collect/ogimage": return self.send_json({"cover": CL.og_image(q.get("u", ""))})
            if path == "/api/collect/getnote/peek": return self.send_json(CL.getnote_peek(q.get("type", "link")))
            if path.startswith("/api/collect/note/"): return self.send_json(CL.note_detail(path.rsplit("/", 1)[1]))
            if path == "/api/collect/img":
                try: return self.send_file(CL.image(q.get("u", "")))
                except Exception: return self.send_error(404)
            if path == "/api/library": return self.send_json(library())
            if path == "/api/jy-assets":
                if q.get("type"): return self.send_json({"items": jy_assets(int(q["type"]))})
                th = jy_thumbs(); cnt = {}
                for it in th["items"].values(): cnt[it["type"]] = cnt.get(it["type"], 0) + 1
                return self.send_json({"busy": bool(th.get("busy")) and not th["items"], "types": [{"type": t, "name": n, "n": len(jy_assets(t)) if t in (1, 49) else cnt.get(t, 0)} for t, n in JY_TYPES]})
            m = re.match(r"^/api/thumb/(\d+)$", path)
            if m:
                try: f = thumb_file(m.group(1))
                except Exception: f = None
                return self.send_file(f) if f else self.send_error(404)
            if path == "/api/version": return self.send_json({"code": CODE_VER})
            if path == "/api/projects": return self.send_json(P.list_projects())
            m = re.match(r"^/api/projects/([^/]+)$", path)
            if m:
                pid = m.group(1); p = P.load(pid); st = P.status(pid)
                sc = jl(P.pdir(pid) / p["script"]) if p.get("script") else None
                files = {"raw": P.raw_files(pid)}
                W = P.W(pid)
                arts = {k: f"/files/projects/{pid}/work/{v}" for k, v in
                        {"preview": "preview.mp4", "timeline": "timeline.json", "captions": "captions.json", "align": "align.json", "roughcut": "roughcut.json",
                         "listen": "rework_listen.m4a"}.items() if (W / v).exists()}
                lays = sorted(f.name for f in (W / "layouts").glob("*.mp4")) if (W / "layouts").exists() else []
                rc = jl(W / "roughcut.json")
                return self.send_json({"project": p, "status": st, "script": sc, "files": files, "artifacts": arts, "layouts": lays,
                                       "align": jl(W / "align.json", []), "roughcut": {"removed": rc.get("removed", []), "takes": rc.get("takes", []), "report": rc.get("report")} if rc else None,
                                       "captions": (jl(W / "captions.json", {}) or {}).get("captions", []), "needs": P.screen_needs(sc) if sc and p.get("mode") != "screencast" else [],
                                       "src": P.src_view(pid, p),   # 12-21 原片时间轴（主素材时长 / 转写分段 / 粗剪的保留·加速·剪掉区间）：时间线画布给没有逐句时间的项目用
                                       "plan": jl(W / "plan.json"), "rework": p.get("mode") == "rework",
                                       "fast": [c for c in (rc or {}).get("cuts", []) if c.get("speed")]})
            return self.send_error(404)
        except Exception as e:
            return self.send_json({"error": str(e)}, 500)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path); path = urllib.parse.unquote(u.path); q = dict(urllib.parse.parse_qsl(u.query))
        try:
            if path == "/api/preview-layout":
                b = self.body(); name = b["name"]; data = b.get("data")
                if data is None:
                    ex = b.get("example") or (sorted((ROOT / "motion/templates" / name / "examples").glob("*.json"))[0].stem)
                    data = jl(ROOT / "motion/templates" / name / "examples" / f"{ex}.json", {})
                url, dur = preview_page(name, b.get("style", "neo-brutal"), b.get("aspect", "16x9"), data)
                return self.send_json({"url": url, "duration": dur, "data": data})
            if path == "/api/projects":
                b = self.body(); pid = P.create(b["title"], b.get("aspect", "9x16"), b.get("style") or "", b.get("script") or None, b.get("mode", "talking"))
                return self.send_json({"id": pid})
            if path == "/api/home/file":   # 首页拖入文稿：txt / md / html / docx 读出正文
                name = Path(q.get("name") or "未命名").name
                n = int(self.headers.get("Content-Length") or 0)
                if n > HOME_FILE_MAX: return self.send_json({"error": "文件超过 10MB"}, 400)
                data, left = b"", n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk: break
                    data += chunk; left -= len(chunk)
                try: text = home_file_text(name, data)
                except ValueError as e: return self.send_json({"error": str(e)}, 400)
                return self.send_json({"ok": True, "name": name, "text": text})
            m = re.match(r"^/api/projects/([^/]+)/([\w-]+)$", path)
            if m:
                pid, act = m.groups()
                if act == "screen-plan":   # 12-15 AI 找录屏起点（转写是本机重活，走 dl 队列）
                    return self.send_json(JOBS.submit("screen-plan", pid, P.screen_plan, pid, (self.body() or {}).get("keys"), lane="dl"))
                if act == "motion-fill":   # 12-15 空录屏位 AI 动效补位
                    return self.send_json(JOBS.submit("motion-fill", pid, P.motion_fill, pid, (self.body() or {}).get("keys"), lane="ai"))
                if act == "motion-craft":   # 12-18 动效工坊：单句精修（draft 渲染预览 / apply 采纳落位）
                    try: return self.send_json(P.motion_craft(pid, self.body()))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "rework":   # 12-15 成片重剪：存要求，重跑 方案→预览 全链
                    b = self.body() or {}; p = P.load(pid)
                    if b.get("note") is not None: p["rework_note"] = str(b["note"])[:2000]; P.save(pid, p)
                    ok = P.run(pid, ["transcribe", "plan", "captions", "align", "layouts", "broll", "timeline", "preview"])
                    return self.send_json({"ok": ok, "msg": "" if ok else "这个项目正在运行"})
                if act == "update":
                    p = P.load(pid); p.update(self.body()); P.save(pid, p); return self.send_json({"ok": True})
                if act == "broll":
                    try: return self.send_json(P.broll_act(pid, self.body()))
                    except (ValueError, MD.MediaError) as e: return self.send_json({"error": str(e)}, 400)
                if act == "run":
                    b = self.body(); ok = P.run(pid, b.get("stages"))
                    return self.send_json({"ok": ok, "msg": "" if ok else "这个项目正在运行"})
                if act == "derive":
                    b = self.body(); nid = P.derive(pid, b.get("title"), b.get("aspect"), b.get("style"))
                    if b.get("run", True): P.run(nid, ["layouts", "timeline", "preview"])
                    return self.send_json({"id": nid})
                if act == "push":
                    ok = P.run(pid, ["push"]); return self.send_json({"ok": ok})
                if act == "open":
                    target = P.pdir(pid) / ("raw" if q.get("what") != "work" else "work")
                    if sys.platform == "darwin": subprocess.Popen(["open", str(target)])
                    return self.send_json({"ok": True, "path": str(target)})
                if act == "upload":
                    name = Path(q["name"]).name; n = int(self.headers.get("Content-Length") or 0)
                    dst = P.pdir(pid) / "raw" / name; left = n
                    with open(dst, "wb") as fh:
                        while left > 0:
                            chunk = self.rfile.read(min(1 << 20, left))
                            if not chunk: break
                            fh.write(chunk); left -= len(chunk)
                    return self.send_json({"ok": True, "name": name})
            m2 = re.match(r"^/api/presets/(\w+)$", path)
            if m2 and m2.group(1) in PRESET_FILES:
                b = self.body()
                if not isinstance(b, dict): raise ValueError("格式不对")
                od = OP.CONF_DIR / "presets"; od.mkdir(parents=True, exist_ok=True)
                f = od / f"{m2.group(1)}.json"
                bak = OP.WORK / "preset_backup"; bak.mkdir(parents=True, exist_ok=True)
                cur = preset_path(m2.group(1))
                if cur.exists(): shutil.copy(cur, bak / f"{m2.group(1)}_{time.strftime('%Y%m%d-%H%M%S')}.json")
                json.dump(b, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                return self.send_json({"ok": True})
            if path == "/api/drafts": return self.send_json(D.new_topic(self.body()))
            mba = re.match(r"^/api/breakdowns/([\w-]+)/(archive|delete|fav)$", path)
            if mba:
                bid, act = mba.groups(); d = (OP.BREAKDOWN / bid).resolve()
                if d.parent != OP.BREAKDOWN.resolve() or not (d / "breakdown.json").exists(): raise ValueError("找不到这条对标")
                if act == "fav":   # 12-09 收藏
                    mf = d / "meta.json"; m = jl(mf, {}) or {}; on = bool(self.body().get("fav", True))
                    m["fav"] = on; m["fav_at"] = time.strftime("%Y-%m-%d %H:%M") if on else None
                    mf.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
                    return self.send_json({"ok": True, "fav": on})
                if act == "archive":
                    mf = d / "meta.json"; m = jl(mf, {}) or {}; on = bool(self.body().get("archived", True))
                    m["archived"] = on; m["archived_at"] = time.strftime("%Y-%m-%d %H:%M") if on else None
                    mf.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
                    return self.send_json({"ok": True, "archived": on})
                # 删除：挪进 breakdown/_trash/，不真删，需要时可以挪回来
                tr = OP.BREAKDOWN / "_trash"; tr.mkdir(parents=True, exist_ok=True)
                shutil.move(str(d), str(tr / f"{bid}_{time.strftime('%Y%m%d-%H%M%S')}"))
                return self.send_json({"ok": True})
            mbq = re.match(r"^/api/breakdowns/([\w-]+)/queue$", path)
            if mbq: return self.send_json(MON.queue(mbq.group(1), self.body().get("on", True)))
            mbf = re.match(r"^/api/breakdowns/([\w-]+)/fetch$", path)
            if mbf: return self.send_json(MON.fetch_async(mbf.group(1)))
            mbt = re.match(r"^/api/breakdowns/([\w-]+)/to-topic$", path)
            if mbt: return self.send_json(D.from_breakdown(mbt.group(1), self.body()))
            if path == "/api/review/refresh": return self.send_json(RV.refresh_auto())
            if path == "/api/collect/to-library": return self.send_json(CL.to_library(self.body()))
            if path == "/api/collect/rows": return self.send_json({"rows": CL.rows(self.body().get("ids"))})
            if path == "/api/collect/getnote": return self.send_json(CL.getnote_collect(self.body()))
            if path == "/api/monitor/resolve": return self.send_json(MON.resolve(self.body().get("url", "")))
            if path == "/api/monitor/accounts": return self.send_json(MON.add_account(self.body()))
            if path == "/api/monitor/run": return self.send_json(MON.run_async(self.body().get("id")))
            # ---- 12-10 AI：模型设置 ----
            if path == "/api/ai/config": return self.send_json(AI.save_config(self.body()))
            if path == "/api/media/config": return self.send_json(MD.save_config(self.body()))
            if path == "/api/director/fav":
                b = self.body(); F = jl(DFAV, {}) or {}; xs = F.setdefault(b.get("kind", ""), [])
                if b.get("on") and b.get("name") not in xs: xs.insert(0, b["name"])
                if not b.get("on") and b.get("name") in xs: xs.remove(b["name"])
                DFAV.parent.mkdir(exist_ok=True); DFAV.write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
                return self.send_json({"favs": F})
            if path == "/api/media/test":
                try: return self.send_json(MD.test_key(self.body().get("site", "Pexels")))
                except MD.MediaError as e: return self.send_json({"error": str(e)}, 400)
            if path == "/api/media/voice-sample":
                import tts as TT
                b = self.body(); vid = re.sub(r"[^\w.\-()]+", "_", b.get("voice") or "")
                if not vid: return self.send_json({"error": "先选一个音色"}, 400)
                out = OP.WORK / "voice_samples" / f"{vid}.mp3"
                try: TT.synthesize(b.get("text") or TT.SAMPLE_TEXT, b.get("voice"), str(out))
                except Exception as e: return self.send_json({"error": str(e)}, 400)
                return self.send_json({"url": f"/files/_work/voice_samples/{out.name}?v={int(out.stat().st_mtime)}"})
            if path == "/api/ai/test": return self.send_json(AI.test(self.body().get("provider") or "deepseek"))
            # ---- 12-10 AI：草稿页写稿 ----
            mwa = re.match(r"^/api/drafts/([^/]+)/ai/([\w-]+)$", path)
            if mwa:
                cid, act = mwa.groups(); bb = self.body()
                if act == "voice": return self.send_json(JOBS.submit("voice", cid, WR.gen_voice, cid, bb.get("extra", "")))
                if act == "revise": return self.send_json(JOBS.submit("revise", cid, WR.revise_voice, cid, bb.get("instruction", ""), bb.get("ids")))
                if act == "voice-save": return self.send_json(WR.save_voice(cid, bb))
                if act == "title-check": return self.send_json(WR.recheck_titles(cid))   # 12-17：标题自检（程序查，不调模型）
                if act == "titles": return self.send_json(JOBS.submit("titles", cid, WR.regen_titles, cid))   # 12-17：稿纸上「重起标题」（调模型，后台任务）
                if act == "confirm": return self.send_json(WR.confirm_voice(cid))
                if act == "director": return self.send_json(JOBS.submit("director", cid, WR.gen_director, cid))
                if act == "regen-lines": return self.send_json(JOBS.submit("director", cid, WR.regen_lines, cid, bb.get("ids") or [], bb.get("instruction", "")))
                if act == "line-visual": return self.send_json(WR.save_line_visual(cid, bb))
                if act == "line-broll": return self.send_json(WR.line_broll(cid, bb))
                if act == "publish": return self.send_json(JOBS.submit("publish", cid, WR.gen_publish, cid))
                if act == "cover": return self.send_json(JOBS.submit("cover-plan", cid, WR.gen_cover, cid))   # 12-15：只写提示词；收图任务由 gen_cover 转投 slow 队列（kind 还是 cover）
                if act == "learn": return self.send_json(JOBS.submit("revise", "learn", WR.learn, cid if cid != "_all" else None))
                if act == "review": return self.send_json(JOBS.submit("review", cid, AN.review, cid))
                raise ValueError("不认识的操作")
            # ---- 12-10 AI：对标库 ----
            if path == "/api/accounts/install": return self.send_json(JOBS.submit("acc-install", "acc:install", ACC.install, lane="dl"))
            if path == "/api/accounts/income": return self.send_json(ACC.add_income(self.body()))
            if path == "/api/accounts/income/delete": return self.send_json(ACC.del_income(self.body().get("id", "")))
            mac = re.match(r"^/api/accounts/(xhs|douyin|bili|wx)/(bind|fetch|unbind)$", path)
            if mac:
                pl, act = mac.groups()
                if act == "unbind": return self.send_json(ACC.unbind(pl))
                return self.send_json(JOBS.submit("acc-" + act, "acc:" + pl, ACC.bind if act == "bind" else ACC.fetch, pl, lane="dl"))
            if path == "/api/home/parse": return self.send_json(FLW.parse(self.body().get("text", "")))
            if path == "/api/home/understand": return self.send_json(FLW.understand(self.body()))
            if path == "/api/flows": return self.send_json(FLW.start(self.body()))
            mfl = re.match(r"^/api/flows/([\w-]+)/(retry|skip|continue|cancel|hide)$", path)
            if mfl:
                fid, act = mfl.groups()
                return self.send_json({"retry": FLW.retry, "skip": FLW.skip, "continue": FLW.cont, "cancel": FLW.cancel, "hide": FLW.hide}[act](fid))
            if path == "/api/bd/ingest":
                bb = self.body(); txt = (bb.get("text") or "").strip()
                if not txt: raise ValueError("先贴链接或分享文本")
                return self.send_json(JOBS.submit("ingest", "ingest:" + str(abs(hash(txt)) % 10**8), AN.ingest_link, txt, (bb.get("auto") if bb.get("auto") in ("none", "dl", "all") else bool(bb.get("auto", True))), lane="dl"))
            mba2 = re.match(r"^/api/breakdowns/([\w-]+)/(download|teardown|fit|deep|apply-library)$", path)
            if mba2:
                bid, act = mba2.groups(); bb = self.body()
                if act == "download": return self.send_json(JOBS.submit("download", bid, AN.download, bid, bool(bb.get("teardown")), lane="dl"))
                if act == "teardown": return self.send_json(JOBS.submit("teardown", bid, AN.teardown, bid, lane="dl"))   # 12-15：拆解里的本机转写 / 切镜是重活，不占 AI 队列
                if act == "fit": return self.send_json(JOBS.submit("fit", bid, AN.fit, bid))
                if act == "deep": return self.send_json(JOBS.submit("deep", bid, AN.deep, bid, lane="dl"))
                if act == "apply-library": return self.send_json(AN.apply_library(bid, bb.get("keys") or []))
            if path == "/api/wbsync": return self.send_json(WBS.sync())
            if path == "/api/monitor/config": return self.send_json(MON.save_config(self.body()))
            if path == "/api/monitor/import-workbuddy": return self.send_json(MON.import_workbuddy())
            mma = re.match(r"^/api/monitor/accounts/(\w+)(/delete)?$", path)
            if mma: return self.send_json(MON.delete_account(mma.group(1)) if mma.group(2) else MON.update_account(mma.group(1), self.body()))
            if path == "/api/config":
                bb = self.body(); c = OP.cfg()
                for k in ("user_name", "persona", "brand_cn", "brand_handle", "drafts_dir"):
                    if k in bb: c[k] = str(bb[k]).strip()
                OP.save_cfg(c)
                return self.send_json({"ok": True})
            if path == "/api/config/import-legacy":
                OP.CONF_DIR.mkdir(parents=True, exist_ok=True); copied = []
                for fn in ("ai_config.json", "media_config.json"):
                    src = Path.home() / ".opencut" / fn; dst = OP.CONF_DIR / fn
                    if src.exists() and not dst.exists():
                        shutil.copy2(src, dst); dst.chmod(0o600); copied.append(fn)
                return self.send_json({"ok": True, "copied": copied})
            ms_ = re.match(r"^/api/drafts/([^/]+)/stats$", path)
            if ms_:
                bb = self.body(); cid = ms_.group(1)
                if bb.get("published_at"): D.save_meta(cid, {"published_at": bb["published_at"], "platform_pub": bb["platform"]})
                return self.send_json(RV.add_snapshot(cid, bb["platform"], bb.get("values") or {}, "manual", bb.get("at") or None))
            mpk = re.match(r"^/api/drafts/([^/]+)/picks(/remove)?$", path)   # 12-10 素材库「添加至草稿」
            if mpk: return self.send_json(D.remove_pick(mpk.group(1), self.body()) if mpk.group(2) else D.add_picks(mpk.group(1), self.body()))
            ml_ = re.match(r"^/api/drafts/([^/]+)/lines$", path)
            if ml_: return self.send_json(D.save_lines(ml_.group(1), self.body()))
            mp_ = re.match(r"^/api/drafts/([^/]+)/publish$", path)
            if mp_: return self.send_json(D.save_publish(mp_.group(1), self.body()))
            md_ = re.match(r"^/api/drafts/([^/]+)/meta$", path)
            if md_: return self.send_json(D.save_meta(md_.group(1), self.body()))
            m2c = re.match(r"^/api/breakdowns/([\w-]+)/cover$", path)
            if m2c: return self.send_json(set_cover(m2c.group(1), self.body()))
            if path == "/api/thumbs/refresh":
                t = jy_thumbs(True); return self.send_json({"n": sum(1 for k, u in t["map"].items() if _exp(u) > time.time()), "new": len(t["items"])})
            if path == "/api/open-drafts":
                if sys.platform == "darwin": subprocess.Popen(["open", "-a", "JianyingPro"])
                return self.send_json({"ok": True})
            if path == "/api/examples/import": return self.send_json(EX.import_all())
            if path == "/api/open-folder":   # 在访达 / 文件管理器里打开数据目录、配置目录或剪映草稿目录
                which = self.body().get("which", "data")
                tgt = {"data": OP.DATA_ROOT, "conf": OP.CONF_DIR, "drafts": Path(OCP.DRAFTS)}.get(which)
                if tgt is None or not tgt.exists(): raise ValueError("这个目录还不存在")
                if sys.platform == "darwin": subprocess.Popen(["open", str(tgt)])
                elif sys.platform.startswith("linux"): subprocess.Popen(["xdg-open", str(tgt)])
                return self.send_json({"ok": True, "path": str(tgt)})
            return self.send_error(404)
        except Exception as e:
            return self.send_json({"error": str(e)}, 500)


def CFG_BRAND():
    c = jl(ROOT / "workbench" / "config.json", {}) or {}
    return {"cn": c.get("brand_cn", "剪辑工作台"), "en": c.get("brand_en", "OneDraft")}


PRESET_FILES = {"looks": "engine/presets/looks.json", "sfx_rules": "engine/presets/sfx_rules.json", "vocab": "engine/presets/vocab.json"}


def preset_path(key):
    """用户改过的预设存 CONF_DIR/presets（.app 包内只读），没改过用包内默认。"""
    return OP.preset_path(key)


_THUMBS = {"t": 0, "map": {}, "items": {}, "sig": [], "checked": 0, "busy": False}
THUMB_DIR = OP.WORK / "thumbs"
JY_TYPES = [(1, "花字"), (49, "气泡"), (48, "字幕模板"), (6, "文字模板"), (18, "文字动画"), (19, "转场"), (13, "视频动画"), (7, "画面特效"), (12, "滤镜"), (2, "贴纸"), (8, "人物特效")]
JY_KEYS = [str(t) for t, _ in JY_TYPES]
JY_DIR = {3340: "in", 3341: "out", 3342: "group", 2066: "in", 2067: "out", 2133: "loop", 39829: "caption"}   # 剪映动画分类 → 入场 / 出场 / 组合 / 循环 / 字幕动画
JY_DIR_CN = {"in": "入场", "out": "出场", "group": "组合", "loop": "循环", "caption": "字幕动画"}


def _exp(u):
    m = re.search(r"x-expires=(\d+)", u or ""); return int(m.group(1)) if m else 0


_JY_LOCK = threading.Lock()
JY_CACHE = OP.WORK / "jy_thumbs.json"


def _jy_sig():
    import glob
    try:
        sys.path.insert(0, str(ROOT / "engine")); from paths import RESSDK
    except Exception: return []
    return sorted([f, os.path.getmtime(f), os.path.getsize(f)] for db in glob.glob(os.path.join(RESSDK, "*", "rp.db")) for f in glob.glob(db + "*"))


def jy_thumbs(force=False):
    """便宜的取法：直接返回内存 / 磁盘缓存；需要时在后台线程里重读剪映资源库（不卡页面）。force=True 时同步重读（「刷新」按钮）。"""
    if not _THUMBS["t"] and JY_CACHE.exists():
        try: _THUMBS.update(json.loads(JY_CACHE.read_text(encoding="utf-8")))
        except Exception: pass
    if force: _jy_refresh(True); return _THUMBS
    if time.time() - _THUMBS.get("checked", 0) > 600 and not _THUMBS.get("busy"):
        _THUMBS["busy"] = True; threading.Thread(target=_jy_refresh, daemon=True).start()
    return _THUMBS


def _jy_refresh(force=False):
    with _JY_LOCK:
        try:
            sig = _jy_sig(); _THUMBS["checked"] = time.time()
            if not force and sig and sig == _THUMBS.get("sig") and _THUMBS.get("map"): return
            _jy_read(); _THUMBS["sig"] = sig
            JY_CACHE.parent.mkdir(parents=True, exist_ok=True)
            JY_CACHE.write_text(json.dumps({k: _THUMBS[k] for k in ("t", "map", "items", "sig")}, ensure_ascii=False), encoding="utf-8")
        except Exception as e: print("读取剪映资源库失败：", e)
        finally: _THUMBS["busy"] = False


def _jy_read():
    """剪映本机资源库里每个花字 / 气泡的预览图地址 + 最近在剪映里刷过、目录里还没有的新条目。
    来源两处（都只读：先复制到临时目录再查）：
      1. rp.db 的 effect 表 static_img（老数据，签名地址大多已过期）
      2. rp.db 的 http_cache 表：剪映每次打开花字 / 气泡面板时缓存的接口返回，里面是新签发的 cover_url（12-04 起主要靠它）
    同一个 ID 取过期时间最晚的地址。返回 {"map": {id: url}, "items": {id: {title, type, vip}}}"""
    import sqlite3, tempfile, glob
    try:
        sys.path.insert(0, str(ROOT / "engine")); from paths import RESSDK
    except Exception: return _THUMBS
    best, items = {}, {}
    def put(k, u):
        if k and u and _exp(u) >= _exp(best.get(str(k), "")): best[str(k)] = u
    def walk(o):
        if isinstance(o, dict):
            ca = o.get("common_attr")
            if isinstance(ca, dict) and str(ca.get("effect_type")) in JY_KEYS:
                cu = ca.get("cover_url") or {}
                if isinstance(cu, str):
                    try: cu = json.loads(cu)
                    except Exception: cu = {"small": cu}
                u = (cu.get("small") or cu.get("medium") or cu.get("large") or "") if isinstance(cu, dict) else ""
                eid = str(ca.get("effect_id") or ca.get("id") or "")
                put(eid, u)
                vip = "is_vip\":true" in str(ca.get("business_info", "")) or '"is_vip":true' in str(ca.get("extra", ""))
                if eid:
                    it = {"title": ca.get("title") or "", "type": int(ca.get("effect_type")), "vip": vip, "md5": ca.get("md5") or ""}
                    try: sx = json.loads(ca.get("sdk_extra") or "{}") if isinstance(ca.get("sdk_extra"), str) else (ca.get("sdk_extra") or {})
                    except Exception: sx = {}
                    tr = sx.get("transition") or {}
                    if tr: it["dur"] = float(tr.get("defaultDura") or 0.5); it["overlap"] = bool(tr.get("isOverlap"))
                    if (sx.get("setting") or {}).get("animation_duration") is not None: it["dur"] = float(sx["setting"]["animation_duration"])
                    if ca.get("third_resource_id_str"): it["res"] = str(ca["third_resource_id_str"])   # 人物 / 画面特效写草稿时的 resource_id
                    ps = (sx.get("setting") or {}).get("effect_adjust_params") or []
                    if ps: it["params"] = [[p_.get("effect_key"), p_.get("default", 0), p_.get("min", 0), p_.get("max", 1)] for p_ in ps if p_.get("effect_key")]
                    ta = o.get("text_animation") or {}
                    if ta.get("duration"): it["dur"] = ta["duration"] / 1000
                    cats = str(ca.get("category_ids") or "")
                    for cid, d_ in JY_DIR.items():
                        if re.search(rf"\b{cid}\b", cats): it["dir"] = d_; break
                    if not it.get("dir") and ta.get("animation_type"): it["dir"] = ta["animation_type"]
                    items[eid] = it
                return
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for db in sorted(glob.glob(os.path.join(RESSDK, "*", "rp.db")), key=os.path.getmtime):
        tmp = tempfile.mkdtemp()
        try:
            for f in glob.glob(db + "*"): shutil.copy(f, tmp)
            c = sqlite3.connect(os.path.join(tmp, "rp.db"))
            cols = {r[1] for r in c.execute("pragma table_info(effect)")}
            if "static_img" in cols:
                for eid, rid, img, typ, title in c.execute(f"select effect_id, id, static_img, effect_type, title from effect where effect_type in ({','.join(JY_KEYS)}) and static_img != ''"):
                    put(eid, img); put(rid, img)
                    if eid and str(eid) not in items: items[str(eid)] = {"title": title or "", "type": int(typ), "vip": False}
            try:
                for (body,) in c.execute("select response_body from http_cache where url like '%effect%' or url like '%panel%'"):
                    try: walk(json.loads(body if isinstance(body, str) else body.decode("utf-8", "ignore")))
                    except Exception: pass
            except Exception: pass
            c.close()
        except Exception as e:
            print("读取剪映资源库失败：", e)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    _THUMBS.update(t=time.time(), map=best, items=items)
    if items:   # 什么都没读到（这台机器没装剪映）就不写：留着原来那份目录，别清空
        try:   # 给 Skill / 包装规则查的目录（只有 ID、名字、类型，没有图片地址）。应用版写进配置目录，不动包里的文件（带签名）
            cat = {name: sorted(({"id": k, **{kk: vv for kk, vv in v.items() if kk != "type"}} for k, v in items.items() if v["type"] == t), key=lambda x: x["title"]) for t, name in JY_TYPES}
            dst = OP.catalog_write_path("jianying_assets.json"); dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(json.dumps(cat, ensure_ascii=False, indent=0), encoding="utf-8")
        except Exception as e: print("剪映素材目录写入失败：", e)


DFAV = OP.WORK / "director_favs.json"   # 12-11 导演稿素材库的收藏（常用的排在最前）


def _bd_report(bid):
    """这条对标还没有 report.html：当场生成一份（纯本地、很快）。生成失败就照常 404（贴链接入库时也会先尝试生成，正常都成功）。"""
    try:
        sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_report
        breakdown_report.build(bid)
    except Exception as e:
        print(f"{bid} 现生成报告失败：", e)


def director_library_full():
    """导演稿素材库：名字 + 预览图（剪映本机缓存的缩略图）+ 收藏。"""
    L = WR.director_library()
    try: jy_thumbs()
    except Exception: pass
    cat = jl(OP.catalog_path("jianying_assets.json"), {}) or {}
    for key, kind in (("transition", "转场"), ("fx", "人物特效"), ("sticker", "贴纸")):
        ids = {}
        for x in cat.get(kind, []):
            if isinstance(x, dict) and x.get("title") and x["title"] not in ids: ids[x["title"]] = str(x.get("id") or "")
        L[key] = [{"name": n, "img": thumb_url(ids.get(n))} for n in L[key]]
    for key, typ in (("huazi", 1), ("textanim", 18)):   # 12-11 重点词动效：花字、文字动画（带预览图，会员的也列）
        try:
            xs = jy_assets(typ)
            if key == "textanim": xs = [x for x in xs if x.get("sub") in ("入场", "出场", "循环")]
            L[key] = [{"name": x["title"], "img": x.get("img"), "vip": bool(x.get("vip")), "sub": x.get("sub", "")} for x in xs if x.get("title")]
        except Exception: L[key] = []
    L["favs"] = jl(DFAV, {}) or {}
    return L


def style_options():
    """12-11 项目页：字幕样式 / 标题样式的可选项。所有包装的字幕样式 + 标题预设 + 花字（含会员）+ 气泡底框，带预览图。"""
    import pack_presets as PK, titles as TT
    caps = []
    for k in PK.list_presets():
        vs = k.get("caption_variants") or [{"id": "", "name": "", "captions": k.get("captions") or {}}]
        for v in vs: caps.append({"pkg": k["id"], "pkg_name": k.get("name"), "variant": v.get("id") or "", "name": v.get("name") or k.get("name"), "captions": v.get("captions") or {}})
    tps = [{"name": n, "font": (d or {}).get("font"), "color": (d or {}).get("color"), "border": (d or {}).get("border"), "bg": (d or {}).get("bg")}
           for n, d in TT.PRESETS.items() if not n.startswith("重点词")]
    out = {"captions": caps, "titles": tps, "favs": jl(DFAV, {}) or {}}
    for key, typ in (("huazi", 1), ("bubble", 49)):
        try: out[key] = [{"name": x["title"], "img": x.get("img"), "vip": bool(x.get("vip"))} for x in jy_assets(typ) if x.get("title")]
        except Exception: out[key] = []
    return out


def jy_assets(typ):
    """某一类剪映素材：本机目录（花字 / 气泡）+ 剪映里刷到过的，带预览图。"""
    th = jy_thumbs(); now = time.time(); seen, out = set(), []
    cached = {f.split(".")[0] for f in os.listdir(THUMB_DIR)} if THUMB_DIR.exists() else set()
    if typ in (1, 49):
        loc = jl(ROOT / "motion/catalog/jianying_local_resources.json", {}) or {}
        for x in loc.get(f"type_{typ}", []):
            eid = str(x.get("effect_id")); seen.add(eid)
            out.append({"id": eid, "title": x.get("title"), "vip": x.get("is_vip")})
    for eid, it in th["items"].items():
        if it["type"] == typ and eid not in seen: seen.add(eid); out.append({"id": eid, "title": it["title"], "vip": it["vip"], "sub": JY_DIR_CN.get(it.get("dir"), "")})
    for h in out:
        u = th["map"].get(h["id"]); ok = bool(u and _exp(u) > now)
        h["img"] = f"/api/thumb/{h['id']}" if (h["id"] in cached or ok) else None; h["raw"] = u if ok else None
    return out


def thumb_url(eid):
    """有本地缓存或有没过期的地址 → 走 /api/thumb 代理（第一次取到后存进 _work/thumbs，之后地址过期也照样显示）。"""
    eid = str(eid or "")
    if not eid: return None
    if any(THUMB_DIR.glob(eid + ".*")): return f"/api/thumb/{eid}"
    u = _THUMBS["map"].get(eid)
    return f"/api/thumb/{eid}" if u and _exp(u) > time.time() else None


def thumb_file(eid):
    hit = sorted(THUMB_DIR.glob(eid + ".*"))
    if hit: return hit[0]
    u = _THUMBS["map"].get(eid)
    if not u: return None
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = r.read(); ct = r.headers.get("Content-Type", "")
    ext = ".webp" if "webp" in ct else ".jpg" if "jpeg" in ct else ".gif" if "gif" in ct else ".png"
    THUMB_DIR.mkdir(parents=True, exist_ok=True); f = THUMB_DIR / (eid + ext); f.write_bytes(data)
    return f


def set_cover(bid, b):
    """换对标封面：上传（data: base64）或网络图片地址（url），也可以 restore 恢复原封面。
    原封面不动（档案只增不改），新图存为 cover_custom_<时间>.<ext>，meta.json 的 cover 指向它，cover_original 记原文件名。"""
    import base64
    d = (OP.BREAKDOWN / bid).resolve()
    if d.parent != OP.BREAKDOWN.resolve() or not (d / "meta.json").exists(): return {"error": "找不到这条拆解"}
    mf = d / "meta.json"; m = json.loads(mf.read_text(encoding="utf-8"))
    if b.get("restore"):
        if m.get("cover_original"): m["cover"] = m.pop("cover_original"); m.pop("cover_source_custom", None)
    else:
        if b.get("data"):
            raw = base64.b64decode(b["data"].split(",", 1)[-1]); src = "上传"
        elif b.get("url"):
            u = b["url"].strip()
            if not re.match(r"^https?://", u): return {"error": "图片地址要以 http:// 或 https:// 开头"}
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36", "Referer": ""})
                with urllib.request.urlopen(req, timeout=20) as r: raw = r.read(20 * 1024 * 1024)
            except Exception as e: return {"error": f"下载失败：{e}。可以先把图片存到电脑上，再用「上传图片」。"}
            src = u
        else: return {"error": "没有收到图片"}
        sig = raw[:16]
        ext = ".png" if sig.startswith(b"\x89PNG") else ".jpg" if sig[:3] == b"\xff\xd8\xff" else ".webp" if sig[8:12] == b"WEBP" else ".gif" if sig[:4] == b"GIF8" else None
        if not ext: return {"error": "这不是图片文件（支持 png / jpg / webp / gif）。如果是网页地址，请在图片上右键「复制图片地址」。"}
        name = f"cover_custom_{time.strftime('%Y%m%d-%H%M%S')}{ext}"; (d / name).write_bytes(raw)
        m.setdefault("cover_original", m.get("cover", "cover.png")); m["cover"] = name; m["cover_source_custom"] = src
    mf.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_readme; breakdown_readme.build_all()
    except Exception as e: print("README 刷新失败：", e)
    return {"ok": True, "cover": m["cover"]}


def _pk_list():
    try:
        import pack_presets as PK; return PK.list_presets()
    except Exception as e: print("包装预设读取失败：", e); return []


def code_version():
    """工作台代码的指纹。启动脚本用它判断正在运行的是不是旧版本。"""
    h = hashlib.md5()
    for f in ("pipeline.py", "server.py"):
        h.update((ROOT / "workbench" / f).read_bytes())
    return h.hexdigest()[:12]


CODE_VER = code_version()


def app_version():
    """给「关于」看的版本号：应用版是 Info.plist 里的（如 0.2.0）；源码运行用代码指纹（和 /api/version 一样）。"""
    if OP.IS_FROZEN and sys.platform == "darwin":
        try:
            import plistlib
            info = Path(sys.executable).resolve().parent.parent / "Info.plist"
            return plistlib.loads(info.read_bytes()).get("CFBundleShortVersionString") or CODE_VER
        except Exception:
            pass
    return CODE_VER


class Server(ThreadingHTTPServer):
    # 默认的等待队列只放得下 5 个连接：浏览器一打开页面就同时来几十个请求，而这个服务每个请求答完就断开
    # （HTTP/1.0），连接是一个接一个新建的——排不上的那些系统直接重置，页面上就是样式表 / 脚本偶发加载不上，
    # 冷启动那一下尤其明显。放宽到系统上限（macOS 默认 128）。
    request_queue_size = 128


def create_server(port=None):
    """初始化后台任务并返回绑定在 127.0.0.1 的 HTTP 服务实例（桌面启动器复用）。"""
    OP.ensure_utf8_locale()   # 读素材时长要经过 libmediainfo：进程不是 UTF-8 locale 时它打不开带中文的文件名
    OP.setup_path()   # 用自带的 ffmpeg（应用版在包里；源码运行是 setup.sh 装到 .tools/ 的，系统里的没带字幕滤镜时）
    try:  # 首次启动：数据目录是空的就载入示例项目
        made = EX.auto_first_run()
        if made.get("projects"): print("已载入示例：", "、".join(made["projects"]))
    except Exception as e: print("示例载入失败：", e)
    try:  # 启动时刷新对标拆解的 README（Obsidian 里看）
        sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_readme; breakdown_readme.build_all()
    except Exception as e: print("拆解 README 生成失败：", e)
    jy_thumbs()   # 后台读剪映资源库，不挡启动
    try:  # 刷新版式目录。应用版不做：程序目录里的文件带着签名，运行时改写会让签名失效，
          # 而且没装剪映的机器上会把内置的剪映素材目录清空——用打包时生成好的那份。
        if not OP.IS_FROZEN and os.access(ROOT / "motion/catalog", os.W_OK): import layout_catalog; layout_catalog.main()
    except Exception as e: print("版式目录生成失败：", e)
    threading.Thread(target=MON.scheduler, daemon=True).start()
    threading.Thread(target=ACC.scheduler, args=(JOBS.submit,), daemon=True).start()   # 已绑定的账号每天自动读一次
    FLW.load_all()   # 首页流水线：上次没跑完的标成「中断了」
    JOBS.start()   # 后台任务（AI 生成 / 下载）
    if WBS.available():
        threading.Thread(target=WBS.scheduler, daemon=True).start()   # 本机装有 WorkBuddy 素材库时才同步
    return Server(("127.0.0.1", port or PORT), H)


def main():
    srv = create_server()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    print(f"OneDraft 剪辑工作台已启动：{url}\n按 Ctrl+C 或关闭窗口即可停止。")
    if os.environ.get("OC_NO_BROWSER") != "1":
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
