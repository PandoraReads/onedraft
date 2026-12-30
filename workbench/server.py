#!/usr/bin/env python3
"""OneDraft 剪辑工作台 · 本地服务（只监听本机 127.0.0.1）。
启动：python3 onedraft.py serve（打开工作台），或 python3 workbench/server.py；应用版由 desktop/launcher.py 启动
浏览器打开 http://127.0.0.1:8766
"""
import hashlib, html, io, json, time, mimetypes, os, re, shutil, subprocess, sys, threading, urllib.parse, urllib.request, webbrowser, zipfile
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from socketserver import TCPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import od_paths as OP
ROOT = OP.CODE_ROOT   # 只读程序资源根目录（engine/、motion/、workbench/）
OP.ensure_dirs()
sys.path.insert(0, str(ROOT / "engine")); sys.path.insert(0, str(ROOT / "motion" / "tools"))
import pipeline as P
import track_engine as TE
import director
import skill_library as SK
from track_motion import capabilities
import drafts as D
import edit_accents as accents
import review as RV
import collect as CL
import monitor as MON
import wbsync as WBS   # 可选：检测到本机有 WorkBuddy 素材库时才启动同步
import flows as FLW   # 12-10 首页流水线
import media as MD   # 12-11 素材站 B-roll + 配音设置
import accounts as ACC   # 12-10 账号绑定（创作者后台）
import ai as AI, jobs as JOBS, writer as WR, analyst as AN   # 12-10 工作台内置 AI：写稿、拆解、检测
import examples as EX   # 示例内容：首次启动载入示范项目 / 草稿 / 对标条目
import project_agent as PA   # 项目页底部悬浮 Agent（自然语言改时间线/运镜/配图/版式）
import paths as OCP
import layout_cache as LC
import layout_search
import motion_trial
import motion_adoptions
import motion_export
from render_motion import build_page, duration_for

PORT = int(os.environ.get("OC_PORT", "8766"))
WEB = HERE / "web"
PREVIEW = OP.WORK / "layout_preview"

CUSTOM_AUDIO_DIR = OP.custom_audio_dir()   # 用户上传的自定义背景音乐 / 音效（应用版的程序目录只读）
CUSTOM_AUDIO_INDEX = CUSTOM_AUDIO_DIR / "index.json"
AUDIO_ALLOWED_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus"}


def _save_custom_audio(sub, filename, data, name=""):
    import hashlib
    sub = "sound_effect" if sub == "sound_effect" else "music"
    ext = Path(filename or "").suffix.lower()
    if ext not in AUDIO_ALLOWED_EXTS:
        raise ValueError("仅支持 MP3 / WAV / M4A / AAC / OGG / FLAC / OPUS 音频文件")
    if not data:
        raise ValueError("上传文件为空")
    CUSTOM_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    aid = "custom-" + hashlib.md5(f"{time.time()}|{filename}|{len(data)}".encode()).hexdigest()[:10]
    saved_name = f"{aid}{ext}"
    (CUSTOM_AUDIO_DIR / saved_name).write_bytes(data)
    clean_name = (name or Path(filename).stem or "未命名音频").strip()[:48]
    entry = {"id": aid, "name": clean_name, "sub": sub, "file": saved_name, "custom": True,
             "uploaded_at": time.strftime("%Y-%m-%d %H:%M"), "drafts": []}
    items = jl(CUSTOM_AUDIO_INDEX, []) or []
    items.insert(0, entry)
    CUSTOM_AUDIO_INDEX.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    return dict(entry, src_url=f"/files/motion/custom_audio/{saved_name}")


def _delete_custom_audio(aid):
    items = jl(CUSTOM_AUDIO_INDEX, []) or []
    kept, removed = [], None
    for it in items:
        if it.get("id") == aid: removed = it
        else: kept.append(it)
    if not removed: raise ValueError(f"找不到自定义音频：{aid}")
    try: (CUSTOM_AUDIO_DIR / removed["file"]).unlink(missing_ok=True)
    except OSError: pass
    CUSTOM_AUDIO_INDEX.write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "id": aid}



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
    html = (OP.template_dir(name) / "template.html").read_text(encoding="utf-8")
    m = re.search(r"data-composition-variables='(.*?)'>", html, re.S)
    try: return json.loads(m.group(1).replace("&#39;", "'")) if m else []
    except Exception: return []


SEMANTIC = {"workflow-flow": "流程", "screen-annotate": "录屏圈注", "vertical-frame": "竖版装饰框", "numbered-list": "编号清单",
            "compare-card": "对比", "quote-card": "金句", "definition-card": "定义", "framework": "框架图", "timeline": "时间线",
            "data-bar": "数据", "tool-card": "工具卡", "news-headline": "新闻标题", "recap": "回顾总结", "series-open": "系列开场",
            "chapter-bar": "章节条", "guide-card": "导流小卡", "pain-solution": "痛点→方案", "brand-outro": "品牌片尾",
            "terminal": "终端打字", "assembly-steps": "组装步骤", "route-map": "路线图", "receipt": "小票清单", "exploded": "拆解图",
            "split-flap": "翻牌揭晓", "detective-board": "线索板", "option-wall": "多方案对比", "quest-list": "任务清单",
            "breaking-news": "突发新闻", "pictogram-beats": "图标卡点", "isometric-stack": "层级堆叠", "before-after": "前后对比",
            "data-story": "折线趋势", "trailer": "下期预告", "mood-forecast": "天气预报", "scoreboard": "比分牌", "comic-panels": "漫画分格", "proof-steps": "逻辑推导",
            "chat-thread": "聊天对话", "notif-stack": "通知轰炸", "ui-morph": "界面变形", "recipe": "配方", "kinetic-quote": "金句搭建",
            "browser-demo": "浏览器演示", "sketch-to-real": "草图到成品", "xray-reveal": "透视揭秘", "hero-stat": "大数字",             "station-path": "站点路线", "ab-split": "双屏对比", "score-gauge": "分数仪表盘",
            "camera-journey": "一镜到底", "tape-title": "胶带大字", "color-wipe": "色块转场",
            "agenda-flash": "目录快闪", "side-tags": "侧边关键词",
            "venn": "维恩图", "quadrant": "四象限矩阵", "logic-tree": "逻辑树", "cycle": "循环图", "fishbone": "鱼骨图", "radar": "雷达图",
            "spy-titles": "间谍片头", "text-flash-cuts": "文字闪切", "game-show": "节奏综艺", "caption-news": "字幕新闻", "news-package": "电视新闻包装", "newsreel": "老电影字幕卡", "kino-montage": "构成主义蒙太奇", "city-symphony": "节拍网格", "countdown": "倒计时分屏",
            "pen-plotter": "绘图仪画曲线", "desktop-flythrough": "应用间穿梭", "living-screencast": "小人演示操作", "security-xray": "安检扫描", "teardown": "分层拆开", "assembly-line": "流水线加工", "instruction-manual": "说明书步骤",
            "transit-map": "线路图生长", "lidar-survey": "点云扫描", "spreadsheet": "表格动画", "pictogram-count": "符号阵列计数", "flow-field": "流线汇聚", "agent-sim": "小人模拟",
            "archive-lighttable": "放大镜核对", "briefing-board": "方案逐项过检", "radar-scan": "雷达扫描", "evidence-timeline": "多源证据", "cutaway": "剖开看内部", "iso-journey": "等距旅程", "long-pan": "长镜头横移", "microgame": "闯关快闪",
            "frame-question": "取景框问题", "term-chain": "概念换算卡", "prompt-form": "提示词表单", "multi-cursor": "多光标协作", "dual-stat": "双数字", "collage-title": "剪报字母", "anime-dash": "速度线冲刺", "boil-list": "抖动手绘清单", "variety-pop": "综艺花字", "pastel-picks": "种草卡片", "retro-lesson": "老科普小课堂", "rubber-sign": "弹跳小人举牌", "sticker-slap": "贴纸拍上来", "brick-stack": "积木搭起来", "glass-hero": "玻璃产品展示", "iso-crowd": "等距小人场景", "popup-book": "立体书翻开", "soft-icons": "柔和 3D 图标", "tilt-shift": "移轴微缩", "pixel-quest": "像素闯关", "aurora-quote": "极光金句", "firefly-text": "萤火聚字", "liquid-morph": "液态变形", "synthwave-title": "合成波片头", "gilded-initial": "金箔首字", "ink-bloom": "水墨晕开", "ukiyo-scroll": "卷轴展开", "pencil-hatch": "彩铅排线", "crayon-page": "蜡笔绘本页", "chalk-board": "粉笔板书", "tablet-sketch": "平板速写", "marker-words": "马克笔大字", "math-derive": "公式推导", "sketchnote-map": "视觉笔记", "whiteboard-flow": "白板讲流程", "pixel-rpg": "像素 RPG 升级", "scope-wave": "示波器波形", "case-file": "复古案卷", "travel-poster": "旅行海报", "silhouette-beat": "剪影律动", "hud-lock": "界面锁定扫描", "office-helper": "办公小助手", "collage-card": "拼贴字幕卡", "ransom-title": "剪报拼字"}
BATCH = {n: 4 for n in ("terminal", "assembly-steps", "route-map", "receipt", "exploded", "split-flap", "detective-board", "option-wall", "quest-list")}
BATCH.update({n: 5 for n in ("breaking-news", "pictogram-beats", "isometric-stack", "before-after", "data-story", "trailer",
                             "mood-forecast", "scoreboard", "comic-panels", "proof-steps")})
BATCH.update({n: 6 for n in ("chat-thread", "notif-stack", "ui-morph", "recipe", "kinetic-quote", "browser-demo", "sketch-to-real",
                             "xray-reveal", "hero-stat")})
BATCH.update({n: 7 for n in ("station-path", "ab-split", "score-gauge")})
BATCH.update({n: 8 for n in ("camera-journey", "tape-title", "color-wipe")})
BATCH.update({n: 9 for n in ("agenda-flash", "side-tags")})
BATCH.update({n: 10 for n in ("venn", "quadrant", "logic-tree", "cycle", "fishbone", "radar")})
BATCH.update({n: 11 for n in ("spy-titles", "text-flash-cuts", "game-show", "caption-news", "news-package", "newsreel", "kino-montage", "city-symphony", "countdown")})
BATCH.update({n: 12 for n in ("pen-plotter", "desktop-flythrough", "living-screencast", "security-xray", "teardown", "assembly-line", "instruction-manual")})
BATCH.update({n: 13 for n in ("transit-map", "lidar-survey", "spreadsheet", "pictogram-count", "flow-field", "agent-sim")})
BATCH.update({n: 14 for n in ("archive-lighttable", "briefing-board", "radar-scan", "evidence-timeline", "cutaway", "iso-journey", "long-pan", "microgame")})
BATCH.update({n: 30 for n in ("frame-question", "dual-stat", "collage-title")})   # 从对标拆解提炼
BATCH.update({"term-chain": 30})   # 对标拆解 dbs13
BATCH.update({n: 30 for n in ("prompt-form", "multi-cursor")})   # 从对标拆解提炼
BATCH.update({n: 15 for n in ("anime-dash", "boil-list", "variety-pop", "pastel-picks", "retro-lesson", "rubber-sign", "sticker-slap")})
BATCH.update({n: 16 for n in ("brick-stack", "glass-hero", "iso-crowd", "popup-book", "soft-icons", "tilt-shift", "pixel-quest", "aurora-quote", "firefly-text", "liquid-morph", "synthwave-title")})
BATCH.update({n: 17 for n in ("gilded-initial", "ink-bloom", "ukiyo-scroll", "pencil-hatch", "crayon-page")})
BATCH.update({n: 18 for n in ("chalk-board", "tablet-sketch", "marker-words", "math-derive", "sketchnote-map", "whiteboard-flow")})
BATCH.update({n: 19 for n in ("pixel-rpg", "scope-wave", "case-file", "travel-poster")})
BATCH.update({n: 20 for n in ("silhouette-beat", "hud-lock", "office-helper")})
BATCH.update({n: 21 for n in ("collage-card", "ransom-title")})
BATCH.update({n: 31 for n in ('bo-title', 'bo-chapter', 'bo-window', 'bo-evidence', 'bo-branch', 'bo-sticky', 'bo-badge', 'bo-flow', 'bo-compare', 'bo-checklist', 'bo-fan', 'bo-phone', 'bo-timeline', 'bo-cycle', 'bo-quote', 'bo-outro')})
SEMANTIC.update({"bo-title": "BO·片头", "bo-chapter": "BO·章节页", "bo-window": "BO·窗口卡群聊", "bo-evidence": "BO·证据墙", "bo-branch": "BO·分支图", "bo-sticky": "BO·便签批注", "bo-badge": "BO·员工工牌", "bo-flow": "BO·流水线", "bo-compare": "BO·前后对比", "bo-checklist": "BO·清单打勾", "bo-fan": "BO·工具卡扇形", "bo-phone": "BO·手机通知", "bo-timeline": "BO·时间线", "bo-cycle": "BO·循环图", "bo-quote": "BO·金句卡", "bo-outro": "BO·片尾"})
BATCH.update({n:32 for n in ("lesson-board","transfer-board","evidence-focus")})
BATCH.update({n: 33 for n in (
    "attention-grid", "balance-scale", "band-gauges", "bookmark-turn", "budget-jars", "cache-reuse",
    "candle-volume", "context-meter", "cost-lifetime", "critical-path", "deal-agenda",
    "delay-caliper", "dot-bridge", "editing-tracks", "file-gather", "flight-ticket", "focus-garden",
    "focus-shift", "globe-route", "growth-race", "inline-revision", "iris-mode", "key-chord-demo",
    "knowledge-links", "name-plaque", "nested-calls", "phrase-gloss", "prism-fan", "queue-buffer",
    "rank-ribbons", "reader-mail", "scatter-relation", "semantic-rerank", "sentence-segments",
    "setting-effect", "signal-superposition", "source-extract", "spine-shelf", "ticket-invite",
    "transfer-stream", "trial-chance", "weekly-timeblocks", "weighted-decision", "word-assembly",
    "zone-pair",
)})
BATCH_NAME = {33: "新增 · 讲解与演示", 32: "新增 · 持续讲解", 99: "自定义上传", 31: "新增 · BotOffice 风格", 21: "新增 · 拼贴包装", 20: "新增 · 平面屏幕胶片", 19: "新增 · 像素仪器印刷", 18: "新增 · 速写板书", 17: "新增 · 工艺与绘画", 16: "新增 · 立体与发光", 15: "新增 · 卡通动画", 30: "新增 · 对标拆解", 14: "新增 · 调查简报", 13: "新增 · 数据地图", 12: "新增 · 演示讲解", 11: "新增 · 片头包装", 10: "新增 · 讲解图表", 9: "更早新增", 8: "更早新增", 7: "更早新增", 6: "更早新增", 5: "更早新增", 4: "更早新增"}
PREVIEWABLE = lambda n: n not in ("screen-annotate", "vertical-frame")


def _custom_audio_list():
    items = jl(CUSTOM_AUDIO_INDEX, []) or []
    out = []
    for it in items:
        if not isinstance(it, dict) or not it.get("id") or not it.get("file"): continue
        if not (CUSTOM_AUDIO_DIR / it["file"]).exists(): continue
        row = dict(it)
        row["custom"] = True
        row["src_url"] = f"/files/motion/custom_audio/{it['file']}"
        row.setdefault("drafts", [])
        out.append(row)
    return out


def library(layouts_only=False):
    T = ROOT / "motion/templates"
    usage = jl(ROOT / "motion/catalog/layout_usage.json", {}) or {}
    u_lays = usage.get("layouts") or {}
    u_intents = usage.get("intents") or []
    iname = {i["id"]: i["name"] for i in u_intents if isinstance(i, dict) and i.get("id")}
    layouts = []
    for d in sorted(T.iterdir()):
        if d.name.startswith("_") or not (d / "template.html").exists(): continue
        ex = sorted(f.stem for f in (d / "examples").glob("*.json")) if (d / "examples").exists() else []
        meta = jl(d / "meta.json", {}) or {} if (d / "meta.json").exists() else {}
        if meta.get("retired"):
            continue
        is_custom = bool(meta.get("custom"))
        u = u_lays.get(d.name) or {}
        its = list(u.get("i") or meta.get("intents") or [])
        bt = 99 if is_custom else BATCH.get(d.name, 1)
        layouts.append({"name": d.name, "label": meta.get("label") or SEMANTIC.get(d.name, d.name), "examples": ex, "vars": layout_vars(d.name), "previewable": PREVIEWABLE(d.name),
                        "custom": is_custom, "batch": bt, "batch_name": BATCH_NAME.get(bt, ""),
                        "intents": its, "intent_names": [iname.get(i, i) for i in its],
                        "tone": u.get("t") or meta.get("tone", ""), "slot": u.get("s") or meta.get("slot", ""),
                        "when": u.get("w") or meta.get("when", ""), "example": u.get("x") or meta.get("example", "")})
    caps = {row["name"]:row.get("capabilities") for row in TE.catalog(P)["layouts"]}
    layouts = [{**l,"capabilities":caps.get(l["name"]) or capabilities(l)} for l in layouts]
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
    if layouts_only:
        return {"layouts":layouts,"intents":u_intents,"styles":styles}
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
    presets = {"looks": jl(ROOT / "engine/presets/looks.json", {}), "sfx_rules": jl(ROOT / "engine/presets/sfx_rules.json", {}),
               "vocab": jl(ROOT / "engine/presets/vocab.json", {})}
    scripts = []
    for f in sorted(OP.SCRIPTS.glob("*/script.json")) if OP.SCRIPTS.exists() else []:
        s = jl(f, {}); dm = jl(f.parent / "draft.json", {}) or {}
        scripts.append({"path": OP.rel(f), "topic": s.get("topic"), "mode": s.get("mode"), "aspect": s.get("aspect"), "record_mode": dm.get("record_mode") or s.get("record_mode") or "talking", "lines": len(s.get("lines", []))})
    bg_mod = P._bg_card_mod()
    return {"brand": CFG_BRAND(), "layouts": layouts, "intents": u_intents, "styles": styles, "audio": audio, "effects": _aroll_fx_options(), "transitions": accents.TRANSITIONS, "kw_opts": _kw_fx_options(), "library": lib, "packaging": _pk_list(), "presenter": P.window_style.schema(), "packaging_redirects": director.PACK_REDIRECTS, "video_profiles": director.PROFILES, "private_preferences": False,
            "bg_cards": bg_mod.list_all_templates(), "bg_card_bezels": bg_mod.BEZEL_STYLES,
            "caption_opts": _caption_custom_options(), "title_opts": _title_options(), "breakdowns": bds, "presets": presets, "scripts": scripts}


def _aroll_fx_options():
    """剪映可用的人物特效列表：常用项排最前，后面接非 VIP 与全部剪映人物特效。"""
    rules = jl(ROOT / "engine/presets/aroll_fx_rules.json", {}) or {}
    people = D.downloaded_assets("人物特效")
    cached = list(dict.fromkeys(x["title"] for x in sorted(people,key=lambda x:x["vip"])))
    favs = [*accents.LOCAL,*cached,*list((rules.get("per_name") or {}).keys())]
    fav_set = set(favs)
    cat = (jl(OP.catalog_path("jianying_assets.json"), {}) or {}).get("人物特效") or []
    by_name = {}
    for x in cat:
        nm = str((x or {}).get("title") or "").strip()
        if not nm: continue
        vip = bool((x or {}).get("vip"))
        if nm not in by_name or (by_name[nm]["vip"] and not vip):
            by_name[nm] = {"name": nm, "vip": vip, "fav": nm in fav_set}
    out, seen = [], set()
    for nm in favs:
        if nm and nm not in seen:
            seen.add(nm)
            out.append(by_name.get(nm, {"name": nm, "vip": False, "fav": True}))
    rest = [v for k, v in by_name.items() if k not in seen]
    rest.sort(key=lambda v: (1 if v["vip"] else 0, v["name"]))
    return [{**v,"local":v["name"] in accents.LOCAL,"cached":v["name"] in cached} for v in [*out,*rest]]


def _kw_fx_options():
    """剪映可用的关键词动效选项（花字 / 入场动画 / 循环动画 / 出场动画）：免费优先。"""
    cat = jl(OP.catalog_path("jianying_assets.json"), {}) or {}
    def _norm(items, limit=200):
        by = {}
        for x in items:
            nm = str((x or {}).get("title") or "").strip()
            if not nm: continue
            vip = bool((x or {}).get("vip"))
            if nm not in by or (by[nm]["vip"] and not vip):
                by[nm] = {"name": nm, "vip": vip}
        arr = sorted(by.values(), key=lambda v: (1 if v["vip"] else 0, v["name"]))
        return arr[:limit]
    anims = cat.get("文字动画") or []
    return {
        "huazi": _norm(cat.get("花字") or [], 240),
        "anim_in": _norm([x for x in anims if (x or {}).get("dir") in ("in", "caption")], 160),
        "anim_loop": _norm([x for x in anims if (x or {}).get("dir") == "loop"], 120),
        "anim_out": _norm([x for x in anims if (x or {}).get("dir") == "out"], 120),
    }


def _title_options():
    import native_titles as titles
    import pyJianYingDraft as draft
    def choices(group,primary):
        names=[v.name for v in group]
        return list(dict.fromkeys([v for v in primary if v in names]+names))
    return {"presets":{k:{"size":v["size"],"intro":v.get("intro")} for k,v in titles.PRESETS.items()},
            "anim_in":choices(draft.TextIntro,["弹入","渐显","向上滑动","打字机","放大"]),
            "anim_loop":choices(draft.TextLoopAnim,["呼吸","闪烁"]),
            "anim_out":choices(draft.TextOutro,["渐隐","向下滑动","缩小"])}


def _caption_custom_options():
    """剪映可用的字幕自定义选项（字体 / 入场动画 / 出场动画）：常用项排最前，后面接 pyJianYingDraft 枚举与剪映本机目录。"""
    def _merge(primary, extra):
        out, seen = [], set()
        for x in list(primary) + list(extra):
            s = str(x or "").strip()
            if s and s not in seen: seen.add(s); out.append(s)
        return out

    base_fonts = ["系统", "新青年体", "抖音美好体", "得意黑", "字语叙黑体_粗体", "优设标题黑", "仓耳舒圆体W02", "思源中宋", "思源粗宋", "LXGWWenKai_Bold"]
    base_in = ["卡拉OK", "弹入", "渐显", "向上滑动", "向下滑动", "向左滑动", "向右滑动", "打字机", "光标打字", "放大", "缩小", "弹出", "上弹", "波浪弹入", "弹簧"]
    base_out = ["渐隐", "向上滑动", "向下滑动", "向左滑动", "向右滑动", "缩小", "弹出", "向下消失", "向右淡出"]
    jy_fonts, jy_in, jy_out = [], [], []
    try:
        import pyJianYingDraft as _d
        jy_fonts = [m.name for m in _d.FontType]
        jy_in = [m.name for m in _d.TextIntro]
        jy_out = [m.name for m in _d.TextOutro]
    except Exception:
        pass
    cat = (jl(OP.catalog_path("jianying_assets.json"), {}) or {}).get("文字动画") or []
    cat_in = [x.get("title") for x in cat if isinstance(x, dict) and x.get("dir") == "in" and x.get("title")]
    cat_out = [x.get("title") for x in cat if isinstance(x, dict) and x.get("dir") == "out" and x.get("title")]
    return {
        "fonts": _merge(base_fonts, jy_fonts),
        "anim_in": _merge(base_in, jy_in + cat_in),
        "anim_out": _merge(base_out, jy_out + cat_out),
    }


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


def preview_template(name):
    LC.validate_name(name)
    tdir = OP.template_dir(name)
    if tdir.is_symlink() or not (tdir/"template.html").is_file():
        raise ValueError("版式不存在")
    return tdir


def preview_page(name, style, aspect, data):
    tdir = preview_template(name)
    style = P.available_style(style) or "handdrawn-notes"
    css = ROOT / "motion/styles" / f"{style}.css"
    extras = OP.template_extra_files(tdir)
    inject = """
<style>html,body{margin:0;overflow:hidden;background:#e9e6df}#root{transform-origin:0 0}</style>
<script>
addEventListener('load',()=>{const r=document.getElementById('root');const fit=()=>{const s=Math.min(innerWidth/r.offsetWidth,innerHeight/r.offsetHeight);r.style.transform=`scale(${s})`;r.style.marginLeft=((innerWidth-r.offsetWidth*s)/2)+'px';r.style.marginTop=((innerHeight-r.offsetHeight*s)/2)+'px'};fit();addEventListener('resize',fit);
document.fonts.ready.then(()=>{const t=window.__timelines.root;t.eventCallback('onComplete',()=>setTimeout(()=>t.restart(),1200));t.play(0);});
addEventListener('message',e=>{const t=window.__timelines.root;if(e.data==='restart')t.restart();if(e.data==='end')t.pause(t.duration());});});
</script>"""
    return LC.get_page(PREVIEW, tdir, css, aspect, data, inject, extras, build_page)


def motion_source(name, style, aspect):
    return motion_export.describe(P, preview_template, name, style, aspect)


MOTION_TRIALS = motion_trial.Trials()


def layout_request(body):
    if not isinstance(body,dict):
        raise ValueError("预览参数无效")
    name = body.get("name")
    aspect, data = LC.parameters(preview_template(name), body)
    url,duration = preview_page(name,body.get("style","neo-brutal"),aspect,data)
    return {"url":url, "duration":duration, "data":data}


_GH_REPO = "PandoraReads/onedraft"
_UPDATE_CACHE = {"ts": 0.0, "data": None}


def _parse_semver(v: str):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", str(v or ""))
    return tuple(int(x) for x in m.groups()) if m else None


def _check_github_update(force: bool = False) -> dict:
    import platform
    now = time.time()
    cur = app_version()
    if not force and _UPDATE_CACHE["data"] and (now - _UPDATE_CACHE["ts"] < 21600):
        res = dict(_UPDATE_CACHE["data"])
        res["current"] = cur
        return res
    url = "https://" + "api.github.com/repos/" + _GH_REPO + "/releases/latest"
    req = urllib.request.Request(url, headers={"User-Agent": "OneDraft-Updater", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            rel = json.loads(resp.read().decode("utf-8", "ignore"))
    except Exception as e:
        return {
            "current": cur, "latest": "", "has_update": False,
            "is_dev": _parse_semver(cur) is None, "release_url": "https://" + "github.com/" + _GH_REPO + "/releases",
            "download_url": "", "asset_name": "", "notes": "", "published_at": "",
            "checked_at": int(now), "error": str(e),
        }
    tag = str(rel.get("tag_name") or "").strip()
    latest = tag.lstrip("vV")
    cur_t, lat_t = _parse_semver(cur), _parse_semver(latest)
    is_dev = cur_t is None
    has_update = bool(cur_t and lat_t and lat_t > cur_t)
    html_url = rel.get("html_url") or ("https://" + "github.com/" + _GH_REPO + "/releases")
    assets = rel.get("assets") or []
    dl_url, asset_name = html_url, ""
    mach = (platform.machine() or "").lower()
    if sys.platform == "darwin":
        dmgs = [a for a in assets if str(a.get("name", "")).lower().endswith(".dmg")]
        pick = None
        if "arm" in mach or "aarch" in mach:
            pick = next((a for a in dmgs if any(k in a.get("name", "").lower() for k in ("arm64", "apple", "silicon"))), None)
        if not pick and dmgs:
            pick = dmgs[0]
        if pick and pick.get("browser_download_url"):
            dl_url, asset_name = pick["browser_download_url"], pick.get("name", "")
    elif sys.platform == "win32":
        exes = [a for a in assets if str(a.get("name", "")).lower().endswith((".exe", ".msi", ".zip"))]
        pick = next((a for a in exes if "win" in a.get("name", "").lower()), exes[0] if exes else None)
        if pick and pick.get("browser_download_url"):
            dl_url, asset_name = pick["browser_download_url"], pick.get("name", "")
    data = {
        "current": cur, "latest": latest or tag, "tag": tag, "has_update": has_update,
        "is_dev": is_dev, "release_url": html_url, "download_url": dl_url, "asset_name": asset_name,
        "notes": str(rel.get("body") or "")[:3000], "published_at": str(rel.get("published_at") or ""),
        "checked_at": int(now), "error": "",
    }
    _UPDATE_CACHE["ts"] = now
    _UPDATE_CACHE["data"] = data
    return dict(data)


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
        return self._serve_file(f, "no-cache")

    def _serve_file(self, f, cache):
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
        self.send_header("Cache-Control", cache); self.end_headers()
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
                for f in ("layout-grid.js", "layout-grid.css", "talk-preview.js", "talk-player.js", "app.css", "app.js", "dialogs.js", "dialogs.css", "surfaces.css", "timeline-ui.js", "motion-versions.js", "motion-versions.css", "clip-media.js", "tracks.js", "tracks.css", "cut-studio.js", "assembly.js", "assembly.css", "direction.js", "direction.css", "skills.js", "skills.css", "drafts.css", "drafts.js", "review.css", "review.js", "fit.css", "ai.css", "model-routes.css", "model-routes.js", "ai.js", "writer.js", "bdai.js", "home.css", "home.js", "review2.js", "theme.css", "icons.js", "broll.js", "pkgset.js", "presenter.js", "presenter.css", "pack-controls.css", "pack-controls.js", "setup.js", "project_agent.css", "studio.js", "project_agent.js"): h = h.replace(f"/web/{f}\"", f"/web/{f}?v={int((WEB / f).stat().st_mtime)}\"")
                b = h.encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b); return
            if path == "/api/layout-cover":
                if self.headers.get("Sec-Fetch-Site") == "cross-site":
                    return self.send_error(403)
                try:
                    import layout_posters
                    result = layout_request(q)
                    busy = any(t.is_alive() for t in tuple(P._running.values()))
                    cover = layout_posters.poster(PREVIEW,result,q.get("aspect","16x9"),
                                                  preview_template(q["name"]),busy)
                    if cover:
                        with LC.protected(cover.parent):
                            return self.send_file(cover)
                    return self.send_json({"error":"封面稍后重试"},503)
                except Exception:
                    return self.send_json({"error":"暂时无法生成封面"},503)
            if path.startswith("/layout-assets/"):
                file = LC.asset_path(path)
                if not file: return self.send_error(404)
                return self._serve_file(file, "private, max-age=31536000, immutable")
            if path == "/api/layout-cache":
                return self.send_json(LC.stats(PREVIEW, legacy=q.get("legacy")=="1"))
            if path.startswith("/web/"): return self.send_file(WEB / path[5:])
            match = re.fullmatch(r"/api/projects/([^/]+)/(motion-preview|source-poster)",path)
            if match:
                import motion_versions
                try:
                    if match[2]=="source-poster":
                        src = motion_versions.poster(P,match[1],q.get("name",""),raw=True)
                    else:
                        src = motion_versions.preview(P,match[1],q.get("shot",""),q.get("version",""),q.get("cut")=="1")
                        if q.get("poster")=="1":
                            src = motion_versions.poster(P,match[1],src)
                    return self.send_file(src)
                except (ValueError,OSError,RuntimeError,subprocess.SubprocessError):
                    return self.send_error(404)
            if path.startswith("/files/"):
                rel = Path(path[7:])
                if rel.parts[:2] == ("motion", "custom_audio"):
                    base = CUSTOM_AUDIO_DIR.resolve()
                    f = (base / Path(*rel.parts[2:])).resolve()
                    if base not in f.parents and f != base: return self.send_error(403)
                    return self.send_file(f)
                if rel.parts[:2] == ("motion", "bg_cards"):
                    base = OP.custom_bg_cards_dir().resolve()
                    f = (base / Path(*rel.parts[2:])).resolve()
                    if base not in f.parents and f != base: return self.send_error(403)
                    return self.send_file(f)
                if rel.parts[:2] == ("_work", "preview"):
                    preview_root = PREVIEW.resolve()
                    f = (preview_root / Path(*rel.parts[2:])).resolve()
                    if preview_root not in f.parents and f != preview_root: return self.send_error(403)
                    if len(rel.parts) >= 5 and rel.parts[2] == "v2":
                        with LC.protected(PREVIEW/"v2"/rel.parts[3]):
                            return self.send_file(f)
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
                    "jianying_installed": bool(OP.jianying_exe()),
                    "legacy_config_available": (Path.home() / ".opencut" / "ai_config.json").exists(),
                    "examples_installed": EX.installed(),
                    "about": c.get("about") or {}, "version": app_version(),
                })
            if path == "/api/drafts": return self.send_json(D.list_drafts())
            if path == "/api/review": return self.send_json(RV.review())
            if path == "/api/review/creation": return self.send_json(RV.creation())
            if path == "/api/review/accounts": return self.send_json(ACC.review_snapshot())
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
                vs_dir = OP.WORK / "voice_samples"
                return self.send_json({**MD.public_config(), "presets": TT.PRESETS, "provider_presets": TT.PROVIDER_PRESETS,
                                       "tts_providers": TT.PROVIDER_META, "sample_text": TT.SAMPLE_TEXT,
                                       "samples": {f.stem: f"/files/_work/voice_samples/{f.name}?v={int(f.stat().st_mtime)}" for f in vs_dir.glob("*.mp3")} if vs_dir.exists() else {}})
            mbr = re.match(r"^/api/projects/([^/]+)/broll$", path)
            if mbr: return self.send_json(P.broll_view(mbr.group(1)))
            mag = re.match(r"^/api/projects/([^/]+)/agent-history$", path)
            if mag: return self.send_json(PA.history(mag.group(1)))
            if path == "/api/agent/history": return self.send_json(PA.history_scoped(q.get("scope", "project"), q.get("id", "")))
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
            if path == "/api/update/check":
                return self.send_json(_check_github_update(force=(q.get("force") == "1")))
            if path == "/api/director-skills":
                try:
                    return self.send_json(SK.library())
                except (OSError,ValueError) as ex:
                    return self.send_json({"error":str(ex)},400)
            if path in ("/api/motion-inspect","/api/motion-review","/api/motion-adoptions","/api/motion-export"):
                local_hosts = {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"}
                if self.headers.get("Host") not in local_hosts or self.headers.get("Sec-Fetch-Site") == "cross-site":
                    return self.send_json({"error":"请从本机工作台操作"},403)
                try:
                    if path == "/api/motion-review":
                        return self.send_json(MOTION_TRIALS.review(q.get("receipt")))
                    if path == "/api/motion-adoptions":
                        return self.send_json(motion_adoptions.history(P,q.get("project"),q.get("layout")))
                    aspect = q.get("aspect","16x9")
                    if path == "/api/motion-export":
                        bundle, filename = motion_export.archive(
                            P,preview_template,build_page,q.get("layout"),q.get("style"),aspect,q.get("version"))
                        self.send_response(200)
                        self.send_header("Content-Type","application/zip")
                        self.send_header("Content-Disposition","attachment; filename*=UTF-8''" + urllib.parse.quote(filename))
                        self.send_header("Content-Length",str(len(bundle)))
                        self.send_header("Cache-Control","no-store")
                        self.send_header("X-Content-Type-Options","nosniff")
                        self.end_headers()
                        return self.wfile.write(bundle)
                    result = motion_trial.inspect(P,preview_template,q.get("layout"),q.get("style"),aspect,q.get("example"))
                    config = result["config"]
                    return self.send_json({**result,"source":motion_source(config["layout"],config["style"],aspect)})
                except (motion_trial.StaleTrial,motion_export.Changed) as ex:
                    return self.send_json({"error":str(ex)},409)
                except (ValueError,TypeError,KeyError,OSError) as ex:
                    return self.send_json({"error":str(ex)},400)
            if path == "/api/layout-search":  # 动效目录检索不读取对标与项目数据
                try:
                    return self.send_json(layout_search.search(
                        library(layouts_only=True), q.get("q",""),
                        intent=q.get("intent",""), capability=q.get("capability",""),
                    ))
                except ValueError as ex:
                    return self.send_json({"error":str(ex)},400)
            if path == "/api/library": return self.send_json(library(layouts_only=True) if q.get("section")=="layouts" else library())
            if path == "/api/bgcards":
                bm = P._bg_card_mod()
                return self.send_json({"items": bm.list_all_templates(), "bezels": bm.BEZEL_STYLES})
            if path == "/api/motion/template-sample":
                data = build_motion_sample_zip()
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", 'attachment; filename="onedraft-motion-template.zip"')
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers(); self.wfile.write(data); return
            if path == "/api/packaging/template-sample":
                data = build_packaging_sample_json()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="onedraft-packaging-template.json"')
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers(); self.wfile.write(data); return
            if path == "/api/jy-assets":
                if q.get("type"): return self.send_json({"items": jy_assets(int(q["type"]))})
                th = jy_thumbs(); cnt = {}
                for it in th["items"].values(): cnt[it["type"]] = cnt.get(it["type"], 0) + 1
                return self.send_json({"busy": bool(th.get("busy")) and not th["items"], "types": [{"type": t, "name": n, "n": len(jy_assets(t)) if t in (1, 49, 8) else cnt.get(t, 0)} for t, n in JY_TYPES]})
            m = re.match(r"^/api/thumb/(\d+)$", path)
            if m:
                try: f = thumb_file(m.group(1))
                except Exception: f = None
                return self.send_file(f) if f else self.send_error(404)
            if path == "/api/version": return self.send_json({"code": CODE_VER})
            if path == "/api/motion-storage":
                import motion_storage
                return self.send_json(motion_storage.projects(P))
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
                alignment = TE.alignment(P,pid,jl(W / "align.json") or [],p,sc,(rc or {}).get("cuts") or [])
                aligned = {a["id"]: a for a in alignment}
                tracks = TE.view(P, pid)
                import motion_versions
                groups = [*motion_versions.view(P,pid,p,tracks["motion_shots"]),
                          *motion_versions.materials(P,pid,p,tracks,files["raw"])]
                shots = P.layout_runs(sc or {}, aligned or None)
                if tracks["active"]:
                    lays = []
                continued = {lid for ids in shots.values() for lid in ids[1:]}
                lays = [name for name in lays if Path(name).stem not in continued]
                draft_id = None
                try:
                    _df = P.draft_script(pid, p)
                    if _df: draft_id = _df.parent.name
                except Exception:
                    pass
                return self.send_json({"project": p, "status": st, "script": sc, "layout_runs": shots, "motion_versions":groups, "track_lines": P.TP.project(sc)["lines"] if tracks["active"] else None, "tracks": tracks, "draft_id": draft_id, "files": files, "artifacts": arts, "layouts": lays,
                                       "align": alignment, "roughcut": {"removed": rc.get("removed", []), "takes": rc.get("takes", []), "report": rc.get("report")} if rc else None,
                                       "captions": (jl(W / "captions.json", {}) or {}).get("captions", []), "bilingual": P.bilingual_view(pid, p),
                                       "needs": P.screen_needs(sc) if sc and p.get("mode") != "screencast" else [],
                                       "src": P.src_view(pid, p),   # 12-21 原片时间轴（主素材时长 / 转写分段 / 粗剪的保留·加速·剪掉区间）：时间线画布给没有逐句时间的项目用
                                       "plan": jl(W / "plan.json"), "rework": p.get("mode") == "rework",
                                       "fast": [c for c in (rc or {}).get("cuts", []) if c.get("speed")]})
            return self.send_error(404)
        except Exception as e:
            return self.send_json({"error": str(e)}, 500)

    def do_POST(self):
        route = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)
        match = re.match(r"^/api/(?:projects|drafts|scripts)/([^/]+)/",route)
        with AI.usage_log.operation(target=match.group(1) if match else ""):
            return self._post_action()

    def _post_action(self):
        u = urllib.parse.urlparse(self.path); path = urllib.parse.unquote(u.path); q = dict(urllib.parse.parse_qsl(u.query))
        try:
            if path == "/api/director-skills":
                origin = self.headers.get("Origin")
                host = self.headers.get("Host","")
                if ((origin and origin not in ("http://"+host,"https://"+host))
                        or self.headers.get_content_type()!="application/json"
                        or self.headers.get("Sec-Fetch-Site")=="cross-site"):
                    return self.send_json({"error":"请从工作台操作"},403)
                try:
                    if not 0 < int(self.headers.get("Content-Length","0")) <= 320000:
                        raise ValueError("请检查技能文件大小")
                    request = self.body()
                    if isinstance(request,dict) and request.get("action")=="preview":
                        return self.send_json(SK.preview(request))
                    return self.send_json(SK.update(request))
                except (OSError, ValueError, RecursionError) as ex:
                    return self.send_json({"error":str(ex)},400)
            if path in ("/api/agent/studio","/api/music-analysis"):
                import studio
                host=self.headers.get("Host","")
                origin=self.headers.get("Origin")
                if ((origin and origin not in ("http://"+host,"https://"+host))
                        or self.headers.get_content_type()!="application/json"
                        or self.headers.get("Sec-Fetch-Site")=="cross-site"):
                    return self.send_json({"error":"请从工作台操作"},403)
                try:
                    if not 0<int(self.headers.get("Content-Length","0"))<=160000:
                        raise ValueError("制作任务请求过长")
                    if path=="/api/music-analysis":
                        import music_director
                        try:
                            return self.send_json(music_director.handle(P,self.body()))
                        except (OSError,KeyError,ValueError,TypeError,AttributeError) as exc:
                            msg=str(exc) if isinstance(exc,ValueError) else "本地配乐不可用，请检查素材"
                            return self.send_json({"error":msg},400)
                    return self.send_json(studio.handle(self.body()))
                except (ValueError,TypeError,OSError,RecursionError) as ex:
                    return self.send_json({"error":str(ex)},400)
            if path == "/api/agent/chat":
                b = self.body() or {}
                try:
                    with AI.usage_log.operation(target=b.get("id","")):
                        return self.send_json(PA.chat_scoped(b.get("scope", "project"), b.get("id", ""), b))
                except (ValueError, AI.AIError) as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/agent/apply":
                b = self.body() or {}
                try: return self.send_json(PA.apply_ops_scoped(b.get("scope", "project"), b.get("id", ""), b))
                except (ValueError, AI.AIError, MD.MediaError) as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/agent/undo":
                b = self.body() or {}
                try: return self.send_json(PA.undo_scoped(b.get("scope", "project"), b.get("id", ""), b))
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/agent/clear":
                b = self.body() or {}
                return self.send_json(PA.clear_history_scoped(b.get("scope", "project"), b.get("id", "")))
            if path in ("/api/motion-try","/api/motion-apply"):
                host = self.headers.get("Host","")
                origin = self.headers.get("Origin")
                local_hosts = {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"}
                if (host not in local_hosts or self.headers.get_content_type() != "application/json"
                        or (origin and origin not in ("http://"+host,"https://"+host))
                        or self.headers.get("Sec-Fetch-Site") == "cross-site"):
                    return self.send_json({"error":"请从本机工作台操作"},403)
                try:
                    if not 0 < int(self.headers.get("Content-Length","0")) <= 128000:
                        raise ValueError("试配请求过长或为空")
                    body = self.body()
                    result = (MOTION_TRIALS.create(P,preview_page,body,motion_source) if path == "/api/motion-try"
                              else MOTION_TRIALS.apply(P,preview_page,body))
                    return self.send_json(result)
                except motion_trial.StaleTrial as ex:
                    return self.send_json({"error":str(ex)},409)
                except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError,subprocess.SubprocessError) as ex:
                    return self.send_json({"error":str(ex)},400)
            if path in ("/api/preview-layout","/api/layout-cache"):
                host = self.headers.get("Host","")
                origin = self.headers.get("Origin")
                if (self.headers.get_content_type() != "application/json"
                        or (origin and origin not in ("http://"+host,"https://"+host))
                        or self.headers.get("Sec-Fetch-Site") == "cross-site"):
                    return self.send_json({"error":"请求来源无效"},403)
                try:
                    body = self.body()
                    if path == "/api/preview-layout":
                        return self.send_json(layout_request(body))
                    if body != {"act":"clear"}:
                        raise ValueError("未知清理操作")
                    LC.trim(PREVIEW,limit=0,target=0,grace=0)
                    return self.send_json(LC.stats(PREVIEW))
                except (ValueError,TypeError,KeyError,RecursionError) as ex:
                    return self.send_json({"error":str(ex)},400)
            if path == "/api/motion/upload":
                try: return self.send_json(upload_motion_template(self.body()))
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/motion/delete":
                try: return self.send_json(delete_motion_template(self.body()))
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/packaging/upload":
                try: return self.send_json(upload_packaging_preset(self.body()))
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/packaging/delete":
                try: return self.send_json(delete_packaging_preset(self.body()))
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/bgcards/upload":
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0 or n > (100 << 20): return self.send_json({"error": "文件大小需在 100MB 以内"}, 400)
                data, left = bytearray(), n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk: break
                    data.extend(chunk); left -= len(chunk)
                try:
                    bm = P._bg_card_mod()
                    it = bm.save_custom_card(q.get("name", ""), q.get("filename", "bg.mp4"), bytes(data), q.get("bezel_style", "aurora-card"), q.get("desc", ""))
                    return self.send_json({"ok": True, "item": it})
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/bgcards/update":
                b = self.body() or {}
                try:
                    it = P._bg_card_mod().update_custom_card(b.get("id", ""), b.get("name"), b.get("bezel_style"), b.get("desc"))
                    return self.send_json({"ok": True, "item": it})
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/bgcards/delete":
                b = self.body() or {}
                try: return self.send_json(P._bg_card_mod().delete_custom_card(b.get("id", "")))
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/audio/upload":
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0 or n > (50 << 20): return self.send_json({"error": "单个音频文件需在 50MB 以内"}, 400)
                data, left = bytearray(), n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk: break
                    data.extend(chunk); left -= len(chunk)
                try:
                    it = _save_custom_audio(q.get("sub", "music"), q.get("filename", "audio.mp3"), bytes(data), q.get("name", ""))
                    return self.send_json({"ok": True, "item": it})
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/audio/delete":
                b = self.body() or {}
                try: return self.send_json(_delete_custom_audio(b.get("id", "")))
                except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
            if path == "/api/projects":
                b = self.body(); pid = P.create(b["title"], b.get("aspect", "9x16"), b.get("style") or "", b.get("script") or None, b.get("mode", "talking"), b.get("video_type","auto"))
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
                if act in ("tracks","direction","assembly","clip-media","motion-choice","motion-cleanup"):
                    origin = self.headers.get("Origin")
                    if ((origin and origin not in ("http://" + self.headers.get("Host",""), "https://" + self.headers.get("Host","")))
                            or self.headers.get_content_type() != "application/json"
                            or self.headers.get("Sec-Fetch-Site") == "cross-site"):
                        return self.send_json({"error":"请从工作台页面操作"},403)
                    try:
                        if act == "motion-cleanup":
                            import motion_storage
                            if not 0 < int(self.headers.get("Content-Length","0")) <= 262144:
                                raise ValueError("清理请求大小无效")
                            return self.send_json(motion_storage.handle(P,pid,self.body()))
                        if act == "motion-choice":
                            import motion_versions
                            if not 0 < int(self.headers.get("Content-Length","0")) <= 16384:
                                return self.send_json({"error":"版本请求大小无效"},400)
                            return self.send_json(motion_versions.choose(P,pid,self.body()))
                        if act == "clip-media":
                            import clip_media
                            if not 0 < int(self.headers.get("Content-Length", "0")) <= 65536:
                                return self.send_json({"error":"素材请求大小无效"}, 400)
                            try:
                                return self.send_json(clip_media.handle(P, pid, self.body()))
                            except RuntimeError as exc:
                                return self.send_json({"error": str(exc)}, 400)
                        if act == "assembly":
                            import assembly
                            return self.send_json(assembly.handle(P,pid,self.body()))
                        if act == "direction":
                            import director_review
                            return self.send_json(director_review.handle(P,pid,self.body()))
                        return self.send_json(TE.update(P,pid,self.body()))
                    except (ValueError, TypeError, KeyError, OSError) as ex:
                        return self.send_json({"error":str(ex)},400)
                if act == "screen-plan":   # 12-15 AI 找录屏起点（转写是本机重活，走 dl 队列）
                    return self.send_json(JOBS.submit("screen-plan", pid, P.screen_plan, pid, (self.body() or {}).get("keys"), lane="dl"))
                if act == "motion-fill":   # 12-15 空录屏位 AI 动效补位
                    return self.send_json(JOBS.submit("motion-fill", pid, P.motion_fill, pid, (self.body() or {}).get("keys"), lane="ai"))
                if act == "motion-craft":   # 12-18 动效工坊：单句精修（draft 渲染预览 / apply 采纳落位）
                    try: return self.send_json(P.motion_craft(pid, self.body()))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "line-layout":    # 项目页单句 Motion 版式修改（save / remove / ai_fill）
                    try: return self.send_json(P.line_layout_act(pid, self.body()))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act in ("timeline-batch", "timeline/batch"):
                    try: return self.send_json(P.timeline_batch(pid, self.body()))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "line-fx":        # 时间线直接编辑导演稿元素（人物特效 / 音效 / 关键词 / 贴纸 / 转场）
                    try: return self.send_json(P.line_fx_act(pid, self.body()))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "captions-polish":  # AI 精修字幕（以导演稿为参考，只修错字不改时间戳）
                    try: return self.send_json(P.captions_polish(pid))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "captions-bilingual":  # 双语字幕（开关/语言/AI翻译/增量同步/单条重译与编辑/样式）
                    try: return self.send_json(P.captions_bilingual_act(pid, self.body()))
                    except (ValueError, AI.AIError) as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "agent-chat":       # 项目页底部悬浮 Agent 对话（生成结构化变更建议）
                    try: return self.send_json(PA.chat(pid, self.body()))
                    except (ValueError, AI.AIError) as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "agent-apply":      # 确认执行 Agent 变更提案并保存撤销快照
                    try: return self.send_json(PA.apply_ops(pid, self.body()))
                    except (ValueError, AI.AIError, MD.MediaError) as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "agent-undo":       # 撤销某次 Agent 变更
                    try: return self.send_json(PA.undo(pid, self.body()))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "agent-clear":      # 清空当前项目 Agent 对话历史
                    return self.send_json(PA.clear_history(pid))
                if act == "motion-analyze":  # AI 分析口播内容：生成动效提示词 + 按决策库判定意图并推荐匹配版式
                    try: return self.send_json(P.motion_analyze(pid, self.body()))
                    except ValueError as ex: return self.send_json({"error": str(ex)}, 400)
                if act == "rework":   # 12-15 成片重剪：存要求，重跑 方案→预览 全链
                    b = self.body() or {}; p = P.load(pid)
                    if b.get("note") is not None: p["rework_note"] = str(b["note"])[:2000]; P.save(pid, p)
                    ok = P.run(pid, ["transcribe", "plan", "captions", "align", "layouts", "broll", "timeline", "preview"])
                    return self.send_json({"ok": ok, "msg": "" if ok else "这个项目正在运行"})
                if act == "update":
                    TE._assert_project(P,pid)
                    P.delivery.update(P,pid,self.body())
                    return self.send_json({"ok":True})
                if act == "broll":
                    try: return self.send_json(P.broll_act(pid, self.body()))
                    except (ValueError, MD.MediaError) as e: return self.send_json({"error": str(e)}, 400)
                if act == "run":
                    b = self.body(); ok = P.run(pid, b.get("stages"))
                    return self.send_json({"ok": ok, "msg": "" if ok else "这个项目正在运行"})
                if act == "derive":
                    b = self.body(); nid = P.derive(pid, b.get("title"), b.get("aspect"), b.get("style"))
                    if b.get("run", True): P.run(nid, ["layouts", "broll", "timeline", "preview"])
                    return self.send_json({"id": nid})
                if act == "push":
                    ok = P.run(pid, ["push"]); return self.send_json({"ok": ok})
                if act == "open":
                    target = P.pdir(pid) / ("raw" if q.get("what") != "work" else "work")
                    if sys.platform == "darwin": subprocess.Popen(["open", str(target)])
                    elif os.name == "nt": os.startfile(str(target))
                    return self.send_json({"ok": True, "path": str(target)})
                if act == "upload":
                    name = Path(q["name"]).name; n = int(self.headers.get("Content-Length") or 0)
                    TE._assert_project(P,pid)
                    origin = self.headers.get("Origin")
                    if self.headers.get("Sec-Fetch-Site")=="cross-site" or (origin and origin not in
                            ("http://"+self.headers.get("Host",""), "https://"+self.headers.get("Host",""))):
                        return self.send_json({"error":"请从工作台导入"},403)
                    if q.get("new") and (n<=0 or Path(name).suffix.lower() not in P.RAW_EXTENSIONS):
                        return self.send_json({"error":"请导入工作台支持的视频、图片或声音文件"},400)
                    dst = P.pdir(pid) / "raw" / name; left = n
                    if dst.is_symlink() or dst.resolve().parent!=(P.pdir(pid)/"raw").resolve():
                        return self.send_json({"error":"素材路径无效"},400)
                    if q.get("new") and dst.exists():
                        return self.send_json({"error":"素材已存在，请使用不同文件名"},409)
                    replacing = dst.exists()
                    if replacing and P.status(pid).get("running"):
                        return self.send_json({"error":"正在剪辑，请稍后替换素材"},409)
                    try:
                        P.delivery.receive(dst,self.rfile,n,exclusive=bool(q.get("new")))
                        project = P.load(pid)
                        if replacing and project.get("mode")!="footage":
                            P.delivery.invalidate(P,pid,name in (project.get("aroll"),project.get("voice_audio")))
                    except FileExistsError:
                        return self.send_json({"error":"素材已存在，请使用不同文件名"},409)
                    except ValueError as exc:
                        return self.send_json({"error":str(exc)},400)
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
            if path in ("/api/ai/config","/api/ai/preview","/api/ai/test"):
                origin, host = self.headers.get("Origin"), self.headers.get("Host","")
                if ((origin and origin not in ("http://"+host,"https://"+host))
                        or self.headers.get_content_type()!="application/json"
                        or self.headers.get("Sec-Fetch-Site")=="cross-site"):
                    return self.send_json({"error":"请从工作台操作"},403)
                try:
                    if not 0<int(self.headers.get("Content-Length","0"))<=500000:
                        raise ValueError("模型设置大小无效")
                    body=self.body()
                    if not isinstance(body,dict):
                        raise ValueError("模型设置格式错误")
                    if path=="/api/ai/preview":
                        return self.send_json(AI.preview(body.get("routing")))
                    if path=="/api/ai/test":
                        return self.send_json(AI.test(body.get("provider")))
                    return self.send_json(AI.save_config(body))
                except (ValueError,AI.AIError) as exc:
                    return self.send_json({"error":str(exc)},400)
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
                prov = (b.get("provider") or TT.active_provider() or "minimax").strip().lower()
                if not vid: return self.send_json({"error": "先选一个音色"}, 400)
                fname = f"{vid}.mp3" if prov == "minimax" else f"{prov}_{vid}.mp3"
                out = OP.WORK / "voice_samples" / fname
                try: TT.synthesize(b.get("text") or TT.SAMPLE_TEXT, b.get("voice"), str(out), provider=prov)
                except Exception as e: return self.send_json({"error": str(e)}, 400)
                return self.send_json({"url": f"/files/_work/voice_samples/{out.name}?v={int(out.stat().st_mtime)}"})
            # ---- 12-10 AI：草稿页写稿 ----
            mwa = re.match(r"^/api/drafts/([^/]+)/ai/([\w-]+)$", path)
            if mwa:
                cid, act = mwa.groups()
                if act in ("cover-info","cover","cover-upload","linked","linked-apply","linked-undo"):
                    origin = self.headers.get("Origin")
                    if self.headers.get("Sec-Fetch-Site")=="cross-site" or (origin and origin not in
                            ("http://"+self.headers.get("Host",""),"https://"+self.headers.get("Host",""))):
                        return self.send_json({"error":"请从工作台操作封面"},403)
                if act=="cover-upload":
                    import cover_batch
                    n = int(self.headers.get("Content-Length") or 0)
                    if n<=0 or n>cover_batch.MAX_UPLOAD:
                        return self.send_json({"error":"封面图片应小于 16 MB"},400)
                    raw = self.rfile.read(n)
                    if len(raw)!=n:
                        return self.send_json({"error":"上传中断，请重试"},400)
                    return self.send_json(cover_batch.upload(WR.cdir(cid),raw))
                bb = self.body()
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
                if act in ("linked","linked-apply","linked-undo"):
                    import linked_edits
                    if act=="linked":
                        return self.send_json({"rows":linked_edits.preview(cid)})
                    return self.send_json((linked_edits.apply if act=="linked-apply" else linked_edits.undo)(cid,bb))
                if act == "cover-info":
                    return self.send_json(WR.cover_info(cid))
                if act == "cover":
                    if bb.get("confirmed") is not True or bb.get("approved")!=WR.cover_info(cid):
                        return self.send_json({"error":"请重新确认封面张数、连接和费用"},400)
                    return self.send_json(JOBS.submit("cover-plan",cid,WR.gen_cover,cid,bb["approved"]))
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
                t = jy_thumbs(True)
                people = D.downloaded_assets("人物特效")
                return self.send_json({"people":len(people),"free":sum(not x["vip"] for x in people),"n": sum(1 for k, u in t["map"].items() if _exp(u) > time.time()), "new": len(t["items"])})
            if path == "/api/open-drafts":
                jy = OP.jianying_exe()
                if sys.platform == "darwin": subprocess.Popen(["open", "-a", "JianyingPro"])
                elif os.name == "nt" and jy: os.startfile(jy)
                return self.send_json({"ok": True})
            if path == "/api/examples/import": return self.send_json(EX.import_all())
            if path == "/api/open-folder":   # 在访达 / 文件管理器里打开数据目录、配置目录或剪映草稿目录
                which = self.body().get("which", "data")
                tgt = {"data": OP.DATA_ROOT, "conf": OP.CONF_DIR, "drafts": Path(OCP.DRAFTS)}.get(which)
                if tgt is None or not tgt.exists(): raise ValueError("这个目录还不存在")
                if sys.platform == "darwin": subprocess.Popen(["open", str(tgt)])
                elif sys.platform.startswith("linux"): subprocess.Popen(["xdg-open", str(tgt)])
                elif os.name == "nt": os.startfile(str(tgt))
                return self.send_json({"ok": True, "path": str(tgt)})
            if path == "/api/open-external":   # Windows 桌面版的窗口是 Chromium 的应用窗口，站外的链接从它里面打开会出一个光秃秃的浏览器窗口：
                                               # 界面把它们交给这里，用系统默认浏览器打开（macOS 的窗口自己就会这么做）
                if not OP.IS_FROZEN: return self.send_error(404)
                u = urllib.parse.urlsplit(str(self.body().get("url") or ""))
                if u.scheme not in ("http", "https") or not u.netloc: raise ValueError("只能打开 http / https 链接")
                threading.Thread(target=webbrowser.open, args=(u.geturl(),), daemon=True).start()   # 默认浏览器第一次被叫起来可能要等一会，别占着这个请求
                return self.send_json({"ok": True})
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


def _jy_dbs():
    """剪映本机资源库的 rp.db。macOS 上在 RESSDK/<一串数字>/rp.db；Windows 版剪映的目录层级不一定一样，那一层找不到就往下找。"""
    import glob
    try:
        sys.path.insert(0, str(ROOT / "engine")); from paths import RESSDK
    except Exception: return []
    return sorted(glob.glob(os.path.join(RESSDK, "*", "rp.db")) or glob.glob(os.path.join(RESSDK, "**", "rp.db"), recursive=True))


def _jy_sig():
    import glob
    return sorted([f, os.path.getmtime(f), os.path.getsize(f)] for db in _jy_dbs() for f in glob.glob(db + "*"))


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
    for db in sorted(_jy_dbs(), key=os.path.getmtime):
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
            import jy_meta
            for eid,row in jy_meta.person_rows(c).items():
                current = items.get(eid,{})
                if not current.get("md5") or jy_meta.downloaded({**row,"id":eid}):
                    items[eid] = {**current,**row,"vip":row["vip"] or bool(current.get("vip"))}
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
            import jy_meta
            if items:
                previous = jy_meta.catalog().get("人物特效",[])
                people = jy_meta.merge_people(previous,cat.get("人物特效",[]))
                TE._atomic(dst,{**cat,"人物特效":people})
                jy_meta.invalidate_catalog()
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
    if typ == 8:
        for x in D.downloaded_assets("人物特效"):
            key = str(x["id"])
            if key not in seen:
                seen.add(key)
                out.append({**x,"id":key,"downloaded":True})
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


CUSTOM_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}$")
CUSTOM_MOTION_MAX = 20 << 20             # 上传的模板包（压缩后）
CUSTOM_MOTION_EXTRACT_MAX = 80 << 20     # 解压后所有文件加起来
CUSTOM_MOTION_FILES = 400                # 解压后的文件数


def _zip_read(zf, info, cap):
    """按块读压缩包里的一个文件，累计超过 cap 字节就停下（压缩包里声明的解压大小可以乱写，不能只信它）。"""
    out = bytearray()
    with zf.open(info) as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk: break
            out += chunk
            if len(out) > cap: raise ValueError(f"压缩包解压后超过 {CUSTOM_MOTION_EXTRACT_MAX >> 20}MB（模板包用不着这么大，是不是带了视频或字体文件？）")
    return bytes(out)


def build_motion_sample_zip():
    """生成可下载的 Motion 自定义版式示例模板包（zip）。"""
    meta = {
        "id": "my-highlight-card",
        "label": "我的重点卡片",
        "duration": 4.5,
        "tone": "通用",
        "intents": ["quote", "concept"],
        "slot": "主体",
        "when": "强调一个核心观点、金句或关键结论",
        "example": "先把最小版本跑通，再逐步打磨细节。",
    }
    demo = {
        "kicker": "核心结论",
        "headline": "先把最小版本跑通，再逐步打磨细节",
        "sub": "OneDraft 自定义 Motion 模板示例 · 可直接修改字段和动画",
        "duration": 4.5,
    }
    tpl_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<link rel="stylesheet" href="style.css">
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 100%; height: 100%; overflow: hidden; background: transparent; }
#root {
  width: __W__px; height: __H__px; position: relative; overflow: hidden;
  background: var(--paper, #F5F2EB);
  font-family: var(--font-sans, "PingFang SC", "Noto Sans SC", sans-serif);
  display: flex; align-items: center; justify-content: center; padding: 7%;
}
.card {
  width: 100%; max-width: 88%;
  background: var(--card, #FFFFFF);
  color: var(--ink, #1C1B18);
  border: 3px solid var(--ink, #1C1B18);
  border-radius: 22px;
  padding: 56px 64px;
  box-shadow: 12px 12px 0 var(--shadow-color, rgba(28, 27, 24, 0.18));
  position: relative;
}
.kicker {
  display: inline-block;
  background: var(--marker, #FFD60A);
  color: var(--ink, #1C1B18);
  font-size: 30px; font-weight: 800;
  padding: 8px 22px; border-radius: 999px;
  margin-bottom: 28px;
}
.headline {
  font-size: 62px; font-weight: 900; line-height: 1.28;
  letter-spacing: -0.02em; margin-bottom: 24px;
}
.bar {
  width: 120px; height: 8px; border-radius: 999px;
  background: var(--pen-red, #E5484D); margin-bottom: 24px;
  transform-origin: left center;
}
.sub {
  font-size: 30px; line-height: 1.5; opacity: 0.72;
}
</style>
</head><body>
<div id="root" data-composition-id="my-highlight-card" data-width="__W__" data-height="__H__" data-duration="__DUR__" data-composition-variables='[{"id":"kicker","label":"顶部小标签","type":"string","default":"核心结论"},{"id":"headline","label":"主标题 / 核心观点","type":"string","default":"先把最小版本跑通，再逐步打磨细节"},{"id":"sub","label":"补充说明","type":"string","default":"OneDraft 自定义 Motion 模板示例"}]'>
  <div class="card" id="card">
    <div class="kicker" id="kicker"></div>
    <div class="headline" id="headline"></div>
    <div class="bar" id="bar"></div>
    <div class="sub" id="sub"></div>
  </div>
</div>
<script src="gsap.min.js"></script>
<script src="vars.js"></script>
<script>
(function () {
  const V = window.__OC_VARS || window.__VARS__ || {};   // 工作台把数据写进 vars.js 的 window.__OC_VARS
  document.getElementById('kicker').textContent = V.kicker || '核心结论';
  document.getElementById('headline').textContent = V.headline || '先把最小版本跑通，再逐步打磨细节';
  document.getElementById('sub').textContent = V.sub || '';
  const dur = Math.max(2.0, Number(V.duration) || 4.5);
  const tl = gsap.timeline({ paused: true });
  tl.from('#card', { y: 42, opacity: 0, scale: 0.96, duration: 0.55, ease: 'power3.out' }, 0)
    .from('#kicker', { y: 18, opacity: 0, duration: 0.4, ease: 'power2.out' }, 0.18)
    .from('#headline', { y: 24, opacity: 0, duration: 0.5, ease: 'power2.out' }, 0.32)
    .from('#bar', { scaleX: 0, duration: 0.45, ease: 'power2.out' }, 0.52)
    .from('#sub', { y: 14, opacity: 0, duration: 0.4, ease: 'power2.out' }, 0.65)
    .to({}, { duration: Math.max(0.5, dur - 1.05) });
  window.__timelines = window.__timelines || {};
  window.__timelines['root'] = tl;
})();
</script>
</body></html>
"""
    readme = """OneDraft 自定义 Motion 版式模板说明
====================================

压缩包结构：
1. template.html（必需）：
   - 画布根节点必须包含 id="root"，并写上 data-width="__W__" data-height="__H__" data-duration="__DUR__"
     （工作台会替换成实际画布大小和时长；样式里的宽高用 __W__px / __H__px）
   - 可在 #root 上用 data-composition-variables='[...]' 声明可编辑字段
   - 页面里引入 vars.js，通过 window.__OC_VARS 读取文案数据
   - 使用 GSAP 构建时间线，并挂载到 window.__timelines['root'] = tl
   - 推荐使用 style.css 提供的 CSS 变量（--paper / --card / --ink / --marker / --pen-red），即可自动适配所有风格包
2. meta.json（推荐）：
   - id：英文小写 + 数字 + 连字符（例如 my-highlight-card）
   - label：中文显示名
   - duration：默认时长（秒）
   - tone / intents / when：供素材库筛选与 AI 选版式参考
3. examples/demo.json（可选）：
   - 预览用的示例数据；如果不提供，上传时会自动按字段默认值生成

修改完成后，把文件重新打包为 .zip（或直接上传单个 template.html）即可在「素材库 → Motion 版式/动效 → 自定义上传」导入。
"""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("my-highlight-card/meta.json", json.dumps(meta, ensure_ascii=False, indent=2))
        zf.writestr("my-highlight-card/template.html", tpl_html)
        zf.writestr("my-highlight-card/examples/demo.json", json.dumps(demo, ensure_ascii=False, indent=2))
        zf.writestr("my-highlight-card/README.txt", readme)
    return buf.getvalue()


def build_packaging_sample_json():
    """生成可下载的包装预设 JSON 模板（含字段说明，可直接修改后上传）。"""
    base = jl(ROOT / "engine/presets/packaging/od-explain.json", {}) or {}
    sample = {
        "_说明": "修改下面的 id（英文小写/数字/连字符）与 name（中文名）后，可在「素材库 → 整片包装 → 自定义上传」直接导入。上传时会自动忽略 _说明 字段。",
        "id": "custom-clean",
        "name": "我的自定义包装",
        "desc": "简洁清晰的个人口播包装预设，按需修改字幕、标题、人像小窗和音效密度。",
        "order": 50,
        "style_pack": base.get("style_pack", "neo-brutal"),
        "caption_variants": base.get("caption_variants") or [{
            "id": "main",
            "name": "黑字黄底",
            "captions": {
                "font": "新青年体", "size": 8.5, "y": -0.78, "color": "#1C1B18",
                "bg": {"color": "#FFE44D", "alpha": 0.92, "round_radius": 0.25},
                "keywords": {"color": "#D9381E"}, "anim_in": "弹入", "anim_out": "渐隐",
            },
        }],
        "titles": base.get("titles") or {"preset": "荧光高亮", "anim_in": "弹入", "sfx": "叮", "y": 0.72},
        "layouts": base.get("layouts") or {"anim_in": "向上滑动", "anim_out": "向下滑动", "sfx": "呼啸"},
        "screens": base.get("screens") or {"layout": "full", "anim_in": "渐显"},
        "chapter": base.get("chapter") or {"style": "top_bar", "transition": "叠化"},
        "pip": base.get("pip") or {"on_broll": True, "shape": "circle", "corner": "br", "scale": 0.28},
        "sfx": base.get("sfx") or {"density": "mid"},
        "bgm": base.get("bgm") or {"volume": 0.22},
        "stickers": base.get("stickers") or {"density": "off", "flavor": "手绘"},
        "aroll_fx": base["aroll_fx"] if isinstance(base.get("aroll_fx"), dict) else {},
        "layout_tones": base.get("layout_tones") or ["清爽", "通用"],
    }
    return json.dumps(sample, ensure_ascii=False, indent=2).encode("utf-8")


def upload_motion_template(body):
    """上传自定义 Motion 版式模板（支持 .zip 包或单个 .html 文件）。"""
    import base64
    b = body or {}
    filename = Path(str(b.get("filename") or "template.html")).name
    raw_b64 = str(b.get("data") or "").strip()
    if not raw_b64:
        raise ValueError("没有收到模板文件，请先选择 .zip 或 .html 文件")
    try:
        raw = base64.b64decode(raw_b64.split(",", 1)[-1])
    except Exception:
        raise ValueError("文件内容解码失败，请重新选择文件")
    if len(raw) > CUSTOM_MOTION_MAX:
        raise ValueError("模板文件超过 20MB 上限")

    ext = Path(filename).suffix.lower()
    files = {}   # rel_posix -> bytes
    if ext == ".zip":
        try:
            zf = zipfile.ZipFile(io.BytesIO(raw))
        except Exception as e:
            raise ValueError(f"ZIP 文件打不开：{e}")
        with zf:
            raw_entries, total = [], 0
            for info in zf.infolist():
                if info.is_dir(): continue
                if len(raw_entries) >= CUSTOM_MOTION_FILES:
                    raise ValueError(f"压缩包里的文件超过 {CUSTOM_MOTION_FILES} 个")
                p = Path(info.filename)
                if p.is_absolute() or ".." in p.parts or any(":" in x or "\\" in x for x in p.parts):
                    raise ValueError(f"压缩包内包含不安全路径：{info.filename}")
                if any(part == "__MACOSX" or part.startswith(".") for part in p.parts):
                    continue
                if info.file_size > CUSTOM_MOTION_EXTRACT_MAX - total:
                    raise ValueError(f"压缩包解压后超过 {CUSTOM_MOTION_EXTRACT_MAX >> 20}MB")
                content = _zip_read(zf, info, CUSTOM_MOTION_EXTRACT_MAX - total)
                total += len(content)
                raw_entries.append((p.parts, content))
        if not raw_entries:
            raise ValueError("压缩包里没有有效文件")
        # 如果全部文件都在同一个顶层目录里，自动剥离这层目录
        top_dirs = {parts[0] for parts, _ in raw_entries if len(parts) > 1}
        strip_top = len(top_dirs) == 1 and all(len(parts) > 1 and parts[0] == next(iter(top_dirs)) for parts, _ in raw_entries)
        for parts, content in raw_entries:
            rel = Path(*(parts[1:] if strip_top else parts)).as_posix()
            files[rel] = content
    elif ext in (".html", ".htm"):
        files["template.html"] = raw
    else:
        raise ValueError("只支持 .zip 模板包或单个 .html 模板文件")

    if "template.html" not in files:
        raise ValueError("模板里缺少 template.html（请确认根目录或单层文件夹下有 template.html）")
    tpl_text = files["template.html"].decode("utf-8", "replace")
    if 'id="root"' not in tpl_text and "id='root'" not in tpl_text:
        raise ValueError("template.html 缺少 id=\"root\" 画布根节点，请参考下载的模板示例")
    if "__timelines" not in tpl_text:
        raise ValueError("template.html 缺少 window.__timelines['root'] 时间线注册，工作台无法控制动画播放")
    if "data-duration" not in tpl_text:
        raise ValueError('template.html 的画布根节点缺少 data-duration="__DUR__"（连同 data-width="__W__" / data-height="__H__"），工作台取不到画布和时长，请参考下载的模板示例')

    meta_in = {}
    if "meta.json" in files:
        try: meta_in = json.loads(files["meta.json"].decode("utf-8-sig"))
        except Exception as e: raise ValueError(f"meta.json 不是合法的 JSON：{e}")
        if not isinstance(meta_in, dict): raise ValueError("meta.json 必须是 JSON 对象")

    m_cid = re.search(r'data-composition-id=["\']([a-z0-9-]+)["\']', tpl_text)
    tid = str(b.get("id") or meta_in.get("id") or (m_cid.group(1) if m_cid else "") or Path(filename).stem).strip().lower()
    tid = re.sub(r"[^a-z0-9-]+", "-", tid).strip("-")
    if not CUSTOM_ID_RE.match(tid):
        raise ValueError("版式 ID 必须为 2–49 位小写英文、数字或连字符（如 my-highlight-card）")

    if (OP.CODE_ROOT / "motion/templates" / tid / "template.html").is_file():
        raise ValueError(f"「{tid}」是系统内置版式，不能覆盖，请换一个自定义 ID")
    tpl_root = OP.custom_templates_dir()   # 自定义版式放配置目录（应用版的程序目录只读，升级也不会丢）
    dst = (tpl_root / tid).resolve()
    if dst.parent != tpl_root.resolve():
        raise ValueError("非法版式 ID")

    existed = dst.exists()
    if existed and not b.get("overwrite"):
        raise ValueError(f"自定义版式「{tid}」已存在，如需覆盖请勾选「覆盖同名自定义版式」")

    label = str(b.get("label") or meta_in.get("label") or tid).strip()
    try:
        dur = float(b.get("duration") if b.get("duration") not in (None, "") else (meta_in.get("duration") or 5.0))
        dur = max(1.0, min(60.0, dur))
    except Exception:
        dur = 5.0
    intents_raw = b.get("intents") if b.get("intents") is not None else meta_in.get("intents") or []
    if isinstance(intents_raw, str):
        intents = [x.strip() for x in re.split(r"[,，\s]+", intents_raw) if x.strip()]
    elif isinstance(intents_raw, list):
        intents = [str(x).strip() for x in intents_raw if str(x).strip()]
    else:
        intents = []
    tone = str(b.get("tone") if b.get("tone") is not None else meta_in.get("tone", "")).strip()
    slot = str(b.get("slot") if b.get("slot") is not None else meta_in.get("slot", "主体")).strip()
    when = str(b.get("when") if b.get("when") is not None else meta_in.get("when", "")).strip()
    example_line = str(b.get("example") if b.get("example") is not None else meta_in.get("example", "")).strip()

    bak_dir = None
    if existed:
        bak_dir = OP.CUSTOM_TRASH / f"_tmp_{tid}_{int(time.time())}"
        bak_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(dst, bak_dir)
        shutil.rmtree(dst)
    try:
        dst.mkdir(parents=True, exist_ok=True)
        for rel, content in files.items():
            out_f = (dst / rel).resolve()
            if dst not in out_f.parents:
                raise ValueError(f"非法文件路径：{rel}")
            out_f.parent.mkdir(parents=True, exist_ok=True)
            out_f.write_bytes(content)

        # 若没有示例 JSON，根据 data-composition-variables 的默认值自动生成 examples/demo.json
        ex_dir = dst / "examples"
        ex_files = sorted(ex_dir.glob("*.json")) if ex_dir.exists() else []
        if not ex_files:
            ex_dir.mkdir(parents=True, exist_ok=True)
            demo_data = {v["id"]: v.get("default", "") for v in layout_vars(tid) if isinstance(v, dict) and v.get("id")}
            demo_data.setdefault("duration", dur)
            (ex_dir / "demo.json").write_text(json.dumps(demo_data, ensure_ascii=False, indent=2), encoding="utf-8")
            ex_files = [ex_dir / "demo.json"]
        demo_data = jl(ex_files[0], {}) or {}

        meta_out = {
            **meta_in,
            "id": tid, "label": label, "duration": dur,
            "intents": intents, "tone": tone, "slot": slot, "when": when, "example": example_line,
            "custom": True, "uploaded_at": time.strftime("%Y-%m-%d %H:%M"),
        }
        (dst / "meta.json").write_text(json.dumps(meta_out, ensure_ascii=False, indent=2), encoding="utf-8")

        # 冒烟测试：确认能正常构建预览页
        url, real_dur = preview_page(tid, "neo-brutal", "16x9", demo_data)
    except Exception as ex:
        shutil.rmtree(dst, ignore_errors=True)
        if bak_dir and bak_dir.exists():
            shutil.move(str(bak_dir), str(dst))
        raise ValueError(f"模板校验或预览构建失败：{ex}")
    finally:
        if bak_dir and bak_dir.exists():
            shutil.rmtree(bak_dir, ignore_errors=True)

    return {"ok": True, "id": tid, "label": label, "preview_url": url, "duration": real_dur}


def delete_motion_template(body):
    tid = str((body or {}).get("id") or "").strip()
    if not CUSTOM_ID_RE.match(tid):
        raise ValueError("无效的版式 ID")
    tpl_root = OP.custom_templates_dir()
    dst = (tpl_root / tid).resolve()
    if dst.parent != tpl_root.resolve() or not dst.is_dir():
        if (OP.CODE_ROOT / "motion/templates" / tid / "template.html").is_file():
            raise ValueError("只能删除自定义上传的版式，系统内置版式不可删除")
        raise ValueError("找不到这个版式")
    tr = OP.CUSTOM_TRASH   # 删掉的先进回收站，误删了还能找回来
    tr.mkdir(parents=True, exist_ok=True)
    shutil.move(str(dst), str(tr / f"motion_{tid}_{time.strftime('%Y%m%d-%H%M%S')}"))
    return {"ok": True, "id": tid}


def upload_packaging_preset(body):
    """上传自定义包装预设 JSON，校验结构后写进配置目录的 presets/packaging/<id>.json（内置的不动）。"""
    b = body or {}
    preset = b.get("preset")
    if preset is None and b.get("raw_json") is not None:
        try: preset = json.loads(str(b.get("raw_json") or ""))
        except Exception as e: raise ValueError(f"JSON 格式有误：{e}")
    if not isinstance(preset, dict):
        raise ValueError("包装预设必须是 JSON 对象")
    preset = dict(preset)
    preset.pop("_说明", None)

    pid = str(b.get("id") or preset.get("id") or "").strip().lower()
    pid = re.sub(r"[^a-z0-9-]+", "-", pid).strip("-")
    if not CUSTOM_ID_RE.match(pid):
        raise ValueError("包装预设 ID 必须为 2–49 位小写英文、数字或连字符（如 custom-clean）")
    name = str(b.get("name") or preset.get("name") or "").strip()
    if not name:
        raise ValueError("请填写包装预设名称（name 字段）")

    for k in ("titles", "layouts", "screens", "chapter", "pip", "sfx", "bgm", "stickers", "aroll_fx"):
        if k in preset and not isinstance(preset[k], dict):
            raise ValueError(f"字段 {k} 必须是 JSON 对象")
    if "pip" in preset:
        config = preset["pip"]
        legacy = {"stack","scale"}
        P.window_style.validate({k:v for k,v in config.items() if k not in legacy})
        if "stack" in config:
            P.window_style.validate(config["stack"])
    if "caption_variants" in preset:
        if not isinstance(preset["caption_variants"], list) or not all(isinstance(x, dict) for x in preset["caption_variants"]):
            raise ValueError("字段 caption_variants 必须是对象数组")
    if "layout_tones" in preset and not isinstance(preset["layout_tones"], list):
        raise ValueError("字段 layout_tones 必须是数组")

    if (OP.CODE_ROOT / "engine/presets/packaging" / f"{pid}.json").is_file() or pid in director.PACK_REDIRECTS:
        raise ValueError(f"「{pid}」是系统内置包装预设，不能覆盖，请换一个自定义 ID")
    pk_dir = OP.custom_packaging_dir()   # 自定义预设放配置目录（应用版的程序目录只读，升级也不会丢）
    pk_dir.mkdir(parents=True, exist_ok=True)
    dst = (pk_dir / f"{pid}.json").resolve()
    if dst.parent != pk_dir.resolve():
        raise ValueError("非法包装预设 ID")
    if dst.exists():
        if not b.get("overwrite"):
            raise ValueError(f"自定义包装预设「{pid}」已存在，如需覆盖请勾选「覆盖同名自定义包装」")
        OP.CUSTOM_TRASH.mkdir(parents=True, exist_ok=True)   # 被覆盖的旧版留一份在回收站
        shutil.copy2(dst, OP.CUSTOM_TRASH / f"packaging_{pid}_{time.strftime('%Y%m%d-%H%M%S')}.json")

    preset["id"] = pid
    preset["name"] = name
    preset.setdefault("order", 50)
    preset["custom"] = True
    preset["uploaded_at"] = time.strftime("%Y-%m-%d %H:%M")
    dst.write_text(json.dumps(preset, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "id": pid, "name": name}


def delete_packaging_preset(body):
    pid = str((body or {}).get("id") or "").strip()
    if not CUSTOM_ID_RE.match(pid):
        raise ValueError("无效的包装预设 ID")
    pk_dir = OP.custom_packaging_dir()
    dst = (pk_dir / f"{pid}.json").resolve()
    if dst.parent != pk_dir.resolve() or not dst.exists():
        if (OP.CODE_ROOT / "engine/presets/packaging" / f"{pid}.json").is_file():
            raise ValueError("只能删除自定义上传的包装预设，系统内置预设不可删除")
        raise ValueError("找不到这个包装预设")
    tr = OP.CUSTOM_TRASH   # 删掉的先进回收站，误删了还能找回来
    tr.mkdir(parents=True, exist_ok=True)
    shutil.move(str(dst), str(tr / f"packaging_{pid}_{time.strftime('%Y%m%d-%H%M%S')}.json"))
    return {"ok": True, "id": pid}


def _pk_list():
    try:
        import pack_presets as PK; return PK.list_presets()
    except Exception as e: print("包装预设读取失败：", e); return []


def code_version():
    """工作台代码的指纹。启动脚本用它判断正在运行的是不是旧版本。"""
    h = hashlib.md5()
    for f in ("pipeline.py", "server.py", "motion_trial.py", "motion_adoptions.py", "motion_export.py"):
        h.update((ROOT / "workbench" / f).read_bytes())
    return h.hexdigest()[:12]


CODE_VER = code_version()


def app_version():
    """给「关于」看的版本号：应用版是打包时写进去的（macOS 在 Info.plist，Windows 在程序目录的 version.txt，如 0.2.0）；源码运行用代码指纹（和 /api/version 一样）。"""
    if OP.IS_FROZEN and sys.platform == "darwin":
        try:
            import plistlib
            info = Path(sys.executable).resolve().parent.parent / "Info.plist"
            return plistlib.loads(info.read_bytes()).get("CFBundleShortVersionString") or CODE_VER
        except Exception:
            pass
    if OP.IS_FROZEN and sys.platform == "win32":
        try:
            v = (OP.CODE_ROOT / "version.txt").read_text(encoding="utf-8").strip()
            if v: return v
        except Exception:
            pass
    return CODE_VER


class Server(ThreadingHTTPServer):
    # 默认的等待队列只放得下 5 个连接：浏览器一打开页面就同时来几十个请求，而这个服务每个请求答完就断开
    # （HTTP/1.0），连接是一个接一个新建的——排不上的那些系统直接重置，页面上就是样式表 / 脚本偶发加载不上，
    # 冷启动那一下尤其明显。放宽到系统上限（macOS 默认 128）。
    request_queue_size = 128

    def server_bind(self):
        # 只监听本机地址，跳过 HTTPServer 启动时可能阻塞数十秒的反向域名查询。
        TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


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
