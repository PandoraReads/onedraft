#!/usr/bin/env python3
"""检查导演稿 script.json 能不能被工作台直接用，并（可选）生成提词稿.md。
- 错误（必须改）：版式名不存在、data 里有版式没有的变量、音效 / 风格 / 标题样式 / 圈注名不在库里、章节编号越界、缺必填字段。
- 提醒（建议看）：估算时长和目标差太多、单句过长、风格突变、录屏没写进素材清单；
  开场没有真实画面（全是动画版式）、音效没写理由 / 太密 / 同一个反复响、错误示范写得太短（容易误伤）。
- 镜头连续性和适配：装饰叠加、同页推进；小格子字太长；动画时长比镜头长（会被截掉）；贴纸名、包装名。
用法：python3 motion/tools/check_script.py scripts/<id>/script.json [--prompter] [--preview [输出.png]]
  --prompter  检查没有错误时，在同目录写 提词稿.md（从导演稿抽出来，两边逐句对应）
  --preview   把每个版式的最后一帧渲染出来拼成一张图（默认写在稿子旁边的 画面预览.png；需要 playwright）
退出码：0 = 没有错误；1 = 有错误。
"""
import json, os, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PACK_REDIRECTS = json.loads((ROOT / "engine/presets/packaging_redirects.json").read_text(encoding="utf-8"))
_WB = ROOT / "workbench"
if _WB.is_dir() and str(_WB) not in sys.path: sys.path.insert(0, str(_WB))   # 目录文件的位置在 workbench/od_paths.py（应用版有一份这台机器扫出来的）


def _assets_file():
    try:
        import od_paths as OP
        return OP.catalog_path("jianying_assets.json")
    except Exception:
        return ROOT / "motion" / "catalog" / "jianying_assets.json"

MODES = {"rebuild": "重构（选题 → 新稿）", "replicate": "复刻（对标 → 稿）", "derive": "二创改写（已有稿 → 改版）", "retopic": "换题重写（已有稿的结构 → 新选题）", "own": "用作者的原稿（逐字保留，只断句配画面）"}
VTYPES = {"aroll", "screen", "layout", "broll", "title"}
CPS = 4.6   # 口播语速估计：每秒字数（含标点折算）
REC_CAP = (90, 6, 8)   # 12-17 单独录的录屏段数上限：估算口播不超过 90 秒最多 6 段，更长的最多 8 段（可改）


def _op():
    """workbench/od_paths.py：能 import 就用它（用户在素材库上传的自定义版式 / 包装预设放在配置目录，要和程序里的叠在一起看）。"""
    try:
        import od_paths
        return od_paths
    except Exception:
        return None


def catalog():
    """版式目录：程序里的 + 用户上传的自定义版式。"""
    f = ROOT / "motion/catalog/layouts.json"
    if not f.exists() and not getattr(sys, "frozen", False):   # 应用版的程序目录只读（带签名），版式目录是打包时生成好的
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "motion/tools/layout_catalog.py")], check=True, capture_output=True)
    op = _op()
    if op:
        try:
            c = op.layout_catalog()
            if isinstance(c, dict) and "layouts" in c: return c
        except Exception as e:
            print("自定义版式的目录条目读取失败：", e)
    return json.loads(f.read_text(encoding="utf-8"))


def usage():
    """版式用途表（意图 → 候选、每个版式什么时候用）：连用户上传的自定义版式的 meta.json 一起。"""
    op = _op()
    if op:
        try: return op.layout_usage()
        except Exception: pass
    return json.loads(USAGE_F.read_text(encoding="utf-8"))


def pk_file(pid):
    """包装预设文件：用户上传的在配置目录，内置的在程序里。"""
    if not isinstance(pid, str) or not re.fullmatch(r"[\w-]{1,96}", pid):
        return ROOT / "engine/presets/packaging/_invalid"
    pid = PACK_REDIRECTS.get(pid, pid)
    op = _op()
    if op:
        try: return op.packaging_preset_path(pid)
        except Exception: pass
    return ROOT / "engine/presets/packaging" / f"{pid}.json"


def tpl_dir(name):
    """版式目录：用户上传了同名的就用上传的。"""
    op = _op()
    if op:
        try: return op.template_dir(name)
        except Exception: pass
    return ROOT / "motion/templates" / name


def spoken_len(t):
    t = re.sub(r"[A-Za-z]+", "字", t or "")          # 一个英文词约等于一个字
    return len(re.sub(r"[\s，。、！？：；,.!?:;“”\"'（）()《》—…·]", "", t))


USAGE_F = pathlib.Path(__file__).resolve().parents[1] / "catalog/layout_usage.json"
FREE = {"chapter-bar", "brand-outro", "vertical-frame", "screen-annotate", "side-tags", "color-wipe"}
if str(ROOT / "workbench") not in sys.path:
    sys.path.insert(0, str(ROOT / "workbench"))
from shot_plan import layout_runs
import track_plan as TP


SHORT_KEYS = {"label", "name", "icon_label", "tag", "k"}


def _cells(v, path=""):
    """版式数据里的「小格子」文字：数组里的字符串、对象里的 label / name。"""
    if isinstance(v, list):
        for i, x in enumerate(v):
            if isinstance(x, str): yield f"{path}[{i}]", x
            elif isinstance(x, dict):
                for k, y in x.items():
                    if k in SHORT_KEYS and isinstance(y, str): yield f"{path}[{i}].{k}", y


def fit_check(sc, W):
    """字放不放得下 + 动画放不放得完。"""
    lines = sc.get("lines") or []
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import render_motion as RM
    except Exception:
        RM = None
    group = sc.get("_track_range")
    runs = {group[0]:group} if group else layout_runs(sc)
    continued = {lid for ids in runs.values() for lid in ids[1:]}
    for i, l in enumerate(lines):
        if l.get("id") in continued:
            continue
        size = len(runs.get(l.get("id"), ())) or 1
        v = lines[i + size - 1].get("visual") or {}
        if v.get("type") != "layout" or not v.get("layout"): continue
        data = v.get("data") or {}; lid = l.get("id")
        long_ = [f"{k}「{t}」" for key, val in data.items() for k, t in _cells(val, key) if spoken_len(t) > 8]
        if long_: W.append(f"{lid}：{v['layout']} 的小格子字太长（每格建议 ≤8 字，解释放口播里）：{'、'.join(long_[:4])}")
        for key in ("title", "headline", "name"):
            t = data.get(key)
            if isinstance(t, str) and spoken_len(t) > (18 if sc.get("aspect") == "16x9" else 14):
                W.append(f"{lid}：{v['layout']} 的 {key}「{t}」偏长，竖版建议 ≤14 字、横版 ≤18 字")
        if RM and not sc.get("_timed"):
            try: need = float(RM.duration_for(v["layout"], data))
            except Exception: need = None
            if need:
                # Same-page additions use aligned entry times, independent of the template's default stagger.
                if size > 1 and l.get("visual") != v:
                    continue
                have = sum(max(1.5, spoken_len(row.get("text") or "") / CPS) for row in lines[i:i+size])
                if need > have + 1.0 and v["layout"] not in ("brand-outro", "chapter-bar") and data.get("bg") != "green":
                    W.append(f"{lid}：{v['layout']} 动画约 {need:.0f} 秒，这里只有约 {have:.0f} 秒就切到下一个画面，后半段会被截掉（先精简条目，或让同一说明跨句承接）")


def preview_jobs(sc):
    if not TP.active(sc):
        return [(l["id"], l["visual"]["layout"], l["visual"].get("data") or {}, l["visual"].get("style"))
                for l in sc.get("lines") or [] if (l.get("visual") or {}).get("type") == "layout"
                and l["visual"].get("layout") not in (None, "brand-outro")]
    # Before recording, use estimated narration lengths. Actual renders use aligned word times.
    from page_state import page_payloads, pages_by_id
    canvas = (1080,1920) if sc.get("aspect")=="9x16" else (1920,1080)
    clock, times = 0, {}
    for line in sc["lines"]:
        end = clock + max(1.5, spoken_len(line.get("text","")) / CPS)
        times[line["id"]] = {"start":clock, "span_end":end}
        clock = end
    inputs = page_payloads(sc,times,[],canvas)
    pages = pages_by_id(sc)
    shots = sorted(pages.values(), key=lambda c:times[c["from"]]["start"])
    return [(c["id"], c["layout"], inputs[c["id"]], pages[c.get("resume") or c["id"]].get("style"))
            for c in shots if c["id"] in inputs and c["layout"]!="brand-outro"]


def preview(sc, script_path, out):
    """把稿子里每个版式的最后一帧渲染出来拼成一张图（需要 playwright / Chromium；命令行里没有渲染器时跑不了）。"""
    import subprocess, shutil, tempfile
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image, ImageDraw, ImageFont
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import render_motion as RM
    asp = sc.get("aspect") or "9x16"; st = (sc.get("style_pack") or "").split("（")[0].split("(")[0].strip()
    pk = sc.get("packaging_preset")
    if pk:
        f = pk_file(pk)
        if f.exists() and not st: st = json.loads(f.read_text(encoding="utf-8")).get("style_pack") or st   # 导演稿写了 style_pack 就以它为准（和工作台新建项目一致）
    css = ROOT / "motion/styles" / f"{st or 'handdrawn-notes'}.css"
    if not css.exists(): css = ROOT / "motion/styles/handdrawn-notes.css"
    jobs = preview_jobs(sc)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="preview-"))
    def go(j):
        lid, name, data, style = j
        sheet = ROOT / "motion/styles" / f"{style}.css" if style and re.fullmatch(r"[\w-]+", style) else css
        try: t = max(.1, float(data.get("_shot_seconds") or RM.duration_for(name, data)) - .3)
        except Exception: t = 4
        df = tmp / f"{lid}.json"; df.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8"); o = tmp / lid
        r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parent / "render_motion.py"), str(tpl_dir(name)), str(sheet if sheet.is_file() else css), asp, str(df), str(o), "--snapshot", str(round(t, 2))], capture_output=True, text=True)
        pngs = sorted(o.glob("*.png")) if o.exists() else []
        return lid, name, (pngs[0] if pngs else None), (r.stderr[-200:] if r.returncode else "")
    with ThreadPoolExecutor(2) as ex: res = list(ex.map(go, jobs))
    w, h = (270, 480) if asp == "9x16" else (480, 270); cols = 6 if asp == "9x16" else 4
    rows = (len(res) + cols - 1) // cols or 1
    S = Image.new("RGB", (w * cols, (h + 34) * rows), "white"); dr = ImageDraw.Draw(S)
    font = None; fp = (_op().cjk_font_file() if _op() else None)   # 系统自带的中文字体（位置按平台，见 workbench/od_paths.py）
    if fp: font = ImageFont.truetype(fp, 20)
    for i, (lid, name, png, err) in enumerate(res):
        x, y = (i % cols) * w, (i // cols) * (h + 34)
        if png: S.paste(Image.open(png).convert("RGB").resize((w, h)), (x, y + 34))
        else: dr.text((x + 8, y + 60), "render failed", fill="red", font=font)
        dr.text((x + 6, y + 6), f"{lid} {name}", fill="black", font=font)
    S.save(out); shutil.rmtree(tmp, ignore_errors=True)
    print(f"画面预览：{out}（{len(res)} 个版式，风格 {css.stem}，{asp}）")


def variety(sc, est, W):
    """检查突兀的风格插入和同句叠加，允许复用与有意留白。"""
    lines = sc.get("lines") or []
    base = sc.get("style_pack")
    for i, line in enumerate(lines):
        visual = line.get("visual") or {}
        decor = [k for k in ("sticker", "kw_fx", "aroll_fx") if line.get(k)]
        if len(decor) + bool(visual.get("title")) > 2:
            W.append(f"{line.get('id')}：同句叠加多种装饰，保留最能表达重点的一种")
        if not 0 < i < len(lines) - 1 or not visual.get("style") or line.get("transition"):
            continue
        sequence = lines[i-1:i+2]
        if any(row.get("chapter") != line.get("chapter") for row in sequence):
            continue
        views = [row.get("visual") or {} for row in sequence]
        left, middle, right = (v.get("style") or base for v in views)
        if left and left == right != middle and all(v.get("type") == "layout" for v in views):
            W.append(f"{line.get('id')}：中间镜头单独切换风格到 {middle}，检查是否应沿用 {left}")
    try:
        U = usage()
    except Exception:
        return
    hard = [l.get("visual", {}).get("layout") for l in lines if (l.get("visual") or {}).get("type") == "layout"]
    unk = sorted({h for h in hard if h and h not in U.get("layouts", {})})
    if unk: W.append(f"这些版式在 layout_usage.json 里还没写用途：{', '.join(unk)}")


def _stickers():
    try:
        A = json.loads(_assets_file().read_text(encoding="utf-8"))
        return {x["title"] for x in A.get("贴纸", [])}
    except Exception:
        return set()


STICKERS = _stickers()
try:
    import pyJianYingDraft as _d
    FX_NAMES = {m.name for m in _d.VideoCharacterEffectType} | {m.name for m in _d.VideoSceneEffectType}
    try:
        _A = json.loads(_assets_file().read_text(encoding="utf-8"))
        FX_NAMES |= {x["title"] for k in ("人物特效", "画面特效") for x in _A.get(k, [])}
    except Exception: pass
except Exception:
    FX_NAMES = set()

import edit_accents
if FX_NAMES:
    FX_NAMES.update(edit_accents.LOCAL)


try:
    _AA = json.loads(_assets_file().read_text(encoding="utf-8"))
    TR_NAMES = {x["title"] for x in _AA.get("转场", []) if isinstance(x, dict)}
    try:
        import pyJianYingDraft as _d2; TR_NAMES |= {m.name for m in _d2.TransitionType}
    except Exception: pass
except Exception:
    TR_NAMES = set()


def picks_check(sc, p, W):
    """12-10：在素材库「添加至草稿」的转场 / 人物特效 / 贴纸等，导演稿必须都用上。"""
    pf = p.parent / "picks.json"
    if not pf.exists(): return
    try: items = json.loads(pf.read_text(encoding="utf-8")).get("items", [])
    except Exception: return
    used = json.dumps(sc, ensure_ascii=False)   # 版式名在 lines 里，风格包在顶层 style_pack
    miss = [f"{x['kind']}「{x['title']}」" for x in items if x.get("title") and x["title"] not in used]
    if miss: W.append(f"指定要用的素材还没用上：{'、'.join(miss)}（见同目录 picks.json）")


def _plain(l, rm=None):
    """这句是不是「素」的：出镜模式只有出镜（至多大字）；录屏即口播无圈注的 screen 算素；配音素材模式（tts）纯 broll 算素。"""
    v = l.get("visual") or {}; t = v.get("type") or "aroll"
    if rm == "screencast" and t == "screen":
        return not v.get("annotate")
    if rm == "tts":
        return t == "broll" or (t == "aroll" and not v.get("layout"))
    return (t == "aroll" and not v.get("layout")) or (t == "screen" and not v.get("need"))


def edit_check(sc, E, W):
    """12-17 剪辑设计（提炼自 onedraft-cut，规则见 workbench/prompts/editing.md）：全片一句重点句，它拿最强的画面，前后各一句保持素。
    返回一行摘要（给页面上的检查结果看）；没写或写错返回 None。"""
    lines = sc.get("lines") or []
    rm = sc.get("record_mode")
    ed = sc.get("edit_design")
    if not isinstance(ed, dict) or not ed.get("key_line"):
        W.append("没写剪辑设计 edit_design：先选定全片唯一一句重点句（结论 / 金句 / 最大的数字），key_line 写它的 id，它前后各一句保持素（规则见 workbench/prompts/editing.md）")
        return None
    by = {l.get("id"): i for i, l in enumerate(lines)}
    k = str(ed["key_line"]); i = by.get(k)
    if i is None:
        E.append(f"edit_design.key_line「{k}」不是 lines 里的句 id")
        return None
    bad = [str(x) for x in (ed.get("plain_lines") or []) if str(x) not in by]
    if bad: W.append(f"edit_design.plain_lines 里有不是句 id 的：{', '.join(bad)}")
    kl = lines[i]; v = kl.get("visual") or {}
    if _plain(kl, rm) and not v.get("title"):
        W.append(f"重点句 {k} 画面太素：给它全片最强的一个画面（版式，或叠大字）")
    if kl.get("transition"): W.append(f"重点句 {k} 写了转场：重点句自己不写转场")
    acc = [n for n, x in (("人物特效", kl.get("aroll_fx")), ("音效", kl.get("sfx")), ("贴纸", kl.get("sticker")), ("重点词花字", kl.get("kw_fx"))) if x]
    if len(acc) > 1: W.append(f"重点句 {k} 叠了 {'+'.join(acc)}：强调只选一种，叠多了等于没重点")
    # A continued page can stay in place while the key idea is explained.
    def page_ids(lid):
        return {c.get("resume") or c["id"] for c in sc.get("motion_shots", [])
                if not c.get("legacy") and by[c["from"]] <= by[lid] <= by[c["to"]]}
    key_pages = page_ids(k)
    for j, pos in ((i - 1, "前"), (i + 1, "后")):
        if not 0 <= j < len(lines): continue
        nb = lines[j]; nv = nb.get("visual") or {}
        lay_ = nv.get("layout") if nv.get("type") == "layout" else None
        same_page = len(key_pages)==1 and page_ids(nb["id"])==key_pages
        if not same_page and lay_ and lay_ not in FREE:
            W.append(f"重点句 {k} 的{pos}一句 {nb.get('id')} 配了版式 {lay_}{'（和重点句同一个版式）' if lay_ == v.get('layout') else ''}：重点句前后各一句保持素（只出镜或纯空镜，至多一句大字）")
        elif not same_page and not _plain(nb, rm):
            W.append(f"重点句 {k} 的{pos}一句 {nb.get('id')} 配了 {nv.get('type')} 画面：重点句前后各一句保持素（只出镜或纯空镜，至多一句大字）")
        on = [n for n, x in (("贴纸", nb.get("sticker")), ("人物特效", nb.get("aroll_fx")), ("转场", nb.get("transition")), ("音效", nb.get("sfx")), ("重点词花字", nb.get("kw_fx"))) if x]
        if on: W.append(f"重点句 {k} 的{pos}一句 {nb.get('id')} 带了 {'+'.join(on)}：留素的句子不加这些")
    pl = "、".join(str(x) for x in (ed.get("plain_lines") or [])) or "（没写）"
    arc = str(ed.get("arc") or "").strip()[:30] or "（没写）"
    return f"剪辑设计：重点句 {k}「{(kl.get('text') or '')[:24]}」— {str(ed.get('why') or '').strip()[:40]}；留素 {pl}；情绪 {arc}"


def _fx_cached(nm):
    if nm in edit_accents.LOCAL: return True
    try:
        A = json.loads(_assets_file().read_text(encoding="utf-8"))
        it = next((x for k in ("人物特效", "画面特效") for x in A.get(k, []) if x["title"] == nm), None)
        if not it: return True
        sub = f"{it['id']}/{it.get('md5', '')}"
        OP = _op(); dflt = OP.jianying_cache_dir("effect") if OP else os.path.expanduser("~/Movies/JianyingPro/User Data/Cache/effect")
        return any(os.path.isdir(os.path.join(b, sub)) for b in (os.environ.get("OC_EFFECT_CACHE") or dflt, os.path.expanduser("~/mnt/effect")))
    except Exception:
        return True


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    p = pathlib.Path(sys.argv[1]).resolve(); prompter = "--prompter" in sys.argv
    sc = json.loads(p.read_text(encoding="utf-8"))
    cat = catalog()
    tracked = TP.active(sc)
    if tracked:
        try:
            TP.check_director(sc,cat)
            sc = TP.project(sc)
        except (TypeError, KeyError, ValueError, AttributeError) as exc:
            print("✗ 错误：独立轨道 " + str(exc))
            sys.exit(1)
    lays = {l["name"]: {v["id"] for v in l["vars"]} | set(l.get("hidden_vars", [])) for l in (*cat["layouts"], *cat.get("legacy_layouts", ()))}
    styles = {s["name"] for s in cat["styles"]}; sfx = set(cat["sfx"]); tps = set(cat["title_presets"]); ann = set(cat["annotate_presets"])
    E, W = [], []

    for k in ("id", "mode", "topic", "aspect", "lines", "title_options", "opening"):
        if not sc.get(k): E.append(f"缺少 `{k}`")
    if sc.get("mode") and sc["mode"] not in MODES: E.append(f"mode 只能是 {' / '.join(MODES)}，现在是 {sc['mode']}")
    if sc.get("mode") in ("replicate",) and not sc.get("ref"): E.append("复刻稿要写 `ref`（对标档案 breakdown/<编号>/breakdown.json）")
    if sc.get("mode") in ("derive", "retopic") and not sc.get("from"): E.append("二创 / 换题稿要写 `from`（原稿 scripts/<id>/script.json）")
    if sc.get("aspect") not in (None, "9x16", "16x9"): E.append("aspect 只能是 9x16 或 16x9")
    sp = (sc.get("style_pack") or "").split("（")[0].split("(")[0].strip()
    if sp and sp not in styles: E.append(f"style_pack `{sp}` 不在风格包里")
    chs = sc.get("chapters") or []
    rm = sc.get("record_mode")
    if rm is None: W.append("没写 record_mode（录制方式）：talking = 口播 + 录屏分开录，screencast = 录屏即口播，tts = 配音 + 素材。工作台按它选模式")
    elif rm not in ("talking", "screencast", "tts"): E.append(f"record_mode 只能是 talking（口播 + 录屏）、screencast（录屏即口播）或 tts（配音 + 素材），现在是 {rm}")
    elif rm == "screencast" and any((l.get("visual") or {}).get("type") == "screen" and (l.get("visual") or {}).get("need") for l in sc.get("lines") or []):
        W.append("record_mode 是录屏即口播，但有录屏句写了 need（单独录的录屏）；录屏即口播的稿子录屏句不用写 need")
    elif rm == "talking" and sc.get("aspect") == "9x16" and not any((l.get("visual") or {}).get("type") == "screen" for l in sc.get("lines") or []):
        pass
    pk = sc.get("packaging_preset")
    if pk and not pk_file(pk).exists():
        E.append(f"packaging_preset `{pk}` 不存在（看 layout_guide.md 的「包装套装」表）")

    ids, total = set(), 0
    hook_real, hook_n, sfx_lines, sfx_count, prev_sfx = False, 0, 0, {}, None
    for i, l in enumerate(sc.get("lines") or []):
        lid = l.get("id") or f"第{i + 1}句"
        if not re.fullmatch(r"L\d+", str(l.get("id", ""))): E.append(f"{lid}：id 要写成 L1、L2…")
        if lid in ids: E.append(f"{lid}：id 重复")
        ids.add(lid)
        v = l.get("visual") or {}
        txt = (l.get("text") or "").strip()
        if not txt and v.get("layout") != "brand-outro": E.append(f"{lid}：缺 text（口播原句）")
        n = spoken_len(txt) if txt not in ("—", "-") else 0; total += n
        if n > 60: W.append(f"{lid}：一句 {n} 字，偏长，录的时候容易卡，考虑拆成两句")
        t = v.get("type")
        if l.get("role") == "hook":
            hook_n += 1
            if t in ("aroll", "screen", "broll") or (t == "layout" and (v.get("data") or {}).get("bg") == "green"): hook_real = True
        if t == "layout" and v.get("layout") == "compare-card" and (v.get("data") or {}).get("mode") == "wrong_right":
            short = [x for x in ((v["data"].get("left") or {}).get("points") or []) if spoken_len(x) <= 3]
            if short: W.append(f"{lid}：错误示范「{'、'.join(short)}」太短，单独一个词被划掉容易让人误会，写成完整的错误说法")
        if t not in VTYPES: E.append(f"{lid}：visual.type 只能是 {' / '.join(sorted(VTYPES))}"); continue
        if t == "layout":
            name = v.get("layout")
            if name not in lays: E.append(f"{lid}：版式 `{name}` 不存在（查 motion/catalog/layouts.md）")
            else:
                bad = [k for k in (v.get("data") or {}) if k not in lays[name]]
                if bad: E.append(f"{lid}：版式 {name} 没有这些变量：{', '.join(bad)}（可用：{', '.join(sorted(lays[name] - {'bg'}))}）")
                if not v.get("data") and name!="screen-annotate": W.append(f"{lid}：版式 {name} 没填 data，会用默认示例文字")
            if v.get("style") and v["style"] not in styles: E.append(f"{lid}：风格 `{v['style']}` 不存在")
        if t == "broll" and not (v.get("query") or "").strip(): E.append(f"{lid}：素材句（broll）要写 visual.query（英文搜索词，比如 \"person typing laptop night\"）")
        if t == "screen":
            if rm != "screencast" and not v.get("need"): E.append(f"{lid}：录屏句要写 visual.need（录屏 A：要录什么）")
            if v.get("annotate") and v["annotate"] not in ann: E.append(f"{lid}：圈注 `{v['annotate']}` 不在 {', '.join(sorted(ann))} 里")
        if v.get("title"):
            if not (v["title"].get("text") or "").strip(): E.append(f"{lid}：visual.title 缺 text")
            if v["title"].get("preset") and v["title"]["preset"] not in tps: E.append(f"{lid}：标题样式 `{v['title']['preset']}` 不存在")
        sfx_items = [l["sfx"]] if isinstance(l.get("sfx"), str) else (l.get("sfx") or [])
        for s in sfx_items:
            if s not in sfx: E.append(f"{lid}：音效 `{s}` 不在库里（查 layouts.md 的音效列表）")
            sfx_count[s] = sfx_count.get(s, 0) + 1
        if l.get("sfx"):
            sfx_lines += 1
            if not (l.get("sfx_reason") or "").strip(): W.append(f"{lid}：加了音效但没写 sfx_reason（这一下为什么要响）")
            if prev_sfx: W.append(f"{lid}：和上一句（{prev_sfx}）连着响音效，容易吵")
            prev_sfx = lid
        else:
            prev_sfx = None
        fx = l.get("aroll_fx")
        if fx and FX_NAMES:
            nm = fx if isinstance(fx, str) else (fx or {}).get("name")
            if nm not in FX_NAMES: E.append(f"{lid}：画面特效「{nm}」不在剪映人物 / 画面特效里（常用：彩色蜡笔描边、人物出场、高光时刻、手写描边）")
            elif not _fx_cached(nm): W.append(f"{lid}：人物特效「{nm}」还没在剪映里下载过，草稿里会显示不完整。先在剪映「特效 → 人物特效」里点一下它")
        trn = l.get("transition")   # 12-10 导演稿逐段写转场
        if trn:
            nm = trn if isinstance(trn, str) else (trn or {}).get("name")
            if TR_NAMES and nm not in TR_NAMES: E.append(f"{lid}：转场「{nm}」不在剪映转场里（查工作台「素材库 → 剪映素材 → 转场」，或 python3 workbench/drafts.py assets 转场）")
            elif l is (sc.get("lines") or [None])[0]: W.append(f"{lid}：第一句不用写转场（转场加在两段之间）")
        stk = l.get("sticker")
        if stk:
            nm = stk if isinstance(stk, str) else (stk or {}).get("name")
            if STICKERS and nm not in STICKERS: E.append(f"{lid}：贴纸「{nm}」不在剪映贴纸库里（查 layout_guide.md 的贴纸表，或工作台「剪映素材 → 贴纸」）")
            if isinstance(stk, dict) and stk.get("pos") and stk["pos"] not in ("tr", "tl", "mr", "ml", "br", "bl", "c"): E.append(f"{lid}：贴纸 pos 只能是 tr/tl/mr/ml/br/bl/c")
        if l.get("chapter") is not None:
            if not isinstance(l["chapter"], int) or not (1 <= l["chapter"] <= len(chs)): E.append(f"{lid}：chapter 是章节序号（1–{len(chs)}），只写在每章第一句上")

    est = round(total / CPS)
    summary = edit_check(sc, E, W)
    picks_check(sc, p, W)
    variety(sc, est, W)
    if tracked:
        by_id = {l["id"]:l for l in sc["lines"]}
        for clip in sc.get("motion_shots", []):
            span = TP.extent(sc,clip)
            lines = [{**by_id[lid],"visual":{"type":"layout","layout":clip["layout"],"data":clip.get("data",{})}} for lid in span]
            fit_check({**sc,"lines":lines,"edit_design":{"hold_layouts":True},"_track_range":span,
                       "_timed":bool(clip.get("events") or clip.get("resume"))}, W)
    else:
        fit_check(sc, W)
    if hook_n and not hook_real: W.append("开场（hook）全是动画版式，没有口播出镜或录屏，前几秒最好有一句真实画面")
    cap = max(3, est // 20)
    if sfx_lines > cap: W.append(f"全片 {sfx_lines} 处音效，约 {est} 秒建议不超过 {cap} 处（默认不加，有明确视觉事件才响）")
    rep = [f"{k}×{n}" for k, n in sfx_count.items() if n > 2]
    if rep: W.append(f"同一个音效反复响：{', '.join(rep)}")
    tgt = sc.get("target_duration")
    if tgt and abs(est - tgt) > max(10, tgt * .25): W.append(f"估算口播约 {est} 秒，目标 {tgt} 秒，差得有点多")
    mats = " ".join(sc.get("materials_needed") or [])
    needs = []
    for l in sc.get("lines") or []:
        v = l.get("visual") or {}
        if v.get("type") == "screen" and v.get("need"):
            k = re.split(r"[：:]", v["need"])[0].strip(); k = re.sub(r"\s*后半$", "", k)
            if k not in needs: needs.append(k)
    if tracked:
        needs = list(dict.fromkeys(TP.slot(c) for c in sc.get("screen_shots",[]) if not c.get("source")))
    miss = [k for k in needs if k not in mats]
    if miss: W.append(f"materials_needed 里没提到：{', '.join(miss)}")
    ns = lambda s: re.sub(r"\s+", "", s)   # 12-17 反方向：素材清单里列了、句子却没用的录屏（白录）
    mrec = []
    for m in sc.get("materials_needed") or []:
        mm = re.match(r"\s*(录屏\s*[A-Za-z]\d*)", str(m))
        if mm and ns(mm.group(1)) not in [ns(x) for x in mrec]: mrec.append(mm.group(1))
    extra = [x for x in mrec if ns(x) not in {ns(y) for y in needs}]
    if extra: W.append(f"materials_needed 多列了句子没用到的录屏：{', '.join(extra)}（只列句子 need 里真用到的，省得白录）")
    sec, c1, c2 = REC_CAP
    if rm == "talking" and len(needs) > (c1 if est <= sec else c2):
        W.append(f"要单独录 {len(needs)} 段录屏，约 {est} 秒的片子建议不超过 {c1 if est <= sec else c2} 段（连续几句讲同一个界面共用一个字母，或改成录屏即口播）")

    print(f"导演稿：{sc.get('topic', '')}（{MODES.get(sc.get('mode'), sc.get('mode'))}，{sc.get('aspect')}）")
    print(f"共 {len(sc.get('lines') or [])} 句，约 {total} 字，估算口播 {est} 秒；录屏 {len(needs)} 段：{', '.join(needs) or '无'}")
    if summary: print(summary)
    for e in E: print("✗ 错误：" + e)
    for w in W: print("△ 提醒：" + w)
    if not E: print("✓ 没有错误，工作台可以直接用")

    if "--preview" in sys.argv:
        i = sys.argv.index("--preview"); out = sys.argv[i + 1] if len(sys.argv) > i + 1 and not sys.argv[i + 1].startswith("--") else str(p.parent / "画面预览.png")
        try: preview(sc, p, out)
        except Exception as e: print(f"△ 画面预览没生成：{e}（命令行里没有浏览器渲染器时生成不了，可先跳过）")
    if prompter and not E:
        out = ["# 提词稿：" + (sc.get("topic") or ""), "", "（照着念即可，口语化没关系；说错直接重说，粗剪会自动保留最后一遍）", ""]
        cur = None
        for l in sc["lines"]:
            txt = (l.get("text") or "").strip()
            if not txt or txt in ("—", "-"): continue
            if l.get("chapter") and chs and 1 <= l["chapter"] <= len(chs) and chs[l["chapter"] - 1] != cur:
                cur = chs[l["chapter"] - 1]; out += [f"## {cur}", ""]
            out += [f"{l['id']}　{txt}", ""]
        if needs:
            out += ["---", "", "## 录屏清单（口播录完再录，不说话、每段前后多留几秒）", ""]
            for m in sc.get("materials_needed") or []:
                out.append(f"- {m}")
            out.append("")
        (p.parent / "提词稿.md").write_text("\n".join(out), encoding="utf-8")
        print(f"已写 {p.parent / '提词稿.md'}")
    sys.exit(1 if E else 0)


if __name__ == "__main__":
    main()
