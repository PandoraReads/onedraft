"""OneDraft · 写稿（12-10）：草稿页里直接生成口播稿 → 作者确认 → 导演稿 → 发布文案 → 封面，不再去 Claude 对话。

文件都写在草稿卡片文件夹 scripts/<id>/：
  voice.json        口播稿（AI 生成 + 作者改 + 确认）；导演稿以它为准
  script.json       导演稿（画面、版式、转场、人物特效）；生成后自动过 check_script，有错自动返修 2 轮
  提词稿.md          check_script --prompter 生成
  发布文案.md        各平台文案（草稿页按格式读）
  ai_log.json       每次生成的记录（模型、轮次、检查结果）
"""
import json, re, subprocess, sys, time, shutil, threading
from pathlib import Path

import ai
import drafts as D
import od_paths as OP
import persona as PN

ROOT = OP.CODE_ROOT   # 程序根目录（只读资源：engine/、motion/）
SCRIPTS = OP.SCRIPTS
PROMPTS = Path(__file__).resolve().parent / "prompts"
MODE_DESC = {"rebuild": "重构：按选题从素材库挑结构，重新组织成新稿", "replicate": "复刻：还原对标的标题公式和开头，结构逐段模仿，内容换成作者的话题",
             "derive": "二创：保留参考的选题、钩子句式和要点顺序，内容换成作者的经验和口吻", "retopic": "换题重写：保留参考稿的结构和节奏，内容换成新选题",
             "outline": "按作者的大纲写：大纲的顺序和要点不改，只补充例子、数字和口语", "own": "用作者的原稿：逐字保留原文，只断句、分章节、做标注"}
INTENT_MODE = {"topic": "rebuild", "derive": "derive", "replicate": "replicate", "outline": "outline", "own": "own"}


def jl(p, d=None):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d


def wj(p, o): Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=2), encoding="utf-8")


def tpl(name, **kw):
    t = (PROMPTS / f"{name}.md").read_text(encoding="utf-8")
    for k, v in kw.items(): t = t.replace("{{" + k + "}}", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return t


def cdir(cid):
    D._meta_path(cid)   # 校验编号
    return SCRIPTS / cid


def log(cid, entry):
    f = cdir(cid) / "ai_log.json"; L = jl(f, []) or []
    L.append({"at": time.strftime("%Y-%m-%d %H:%M:%S"), **entry}); wj(f, L[-50:])


# ---------------- 共用材料 ----------------
def prefs():
    t = ""
    try: t = (SCRIPTS / "修改记录.md").read_text(encoding="utf-8")
    except Exception: pass
    rows = [ln for ln in t.splitlines() if ln.startswith("|") and not ln.startswith("|---") and "作者改了什么" not in ln]
    return "\n".join(rows[-60:]) or "（还没有记录）"


def common(): return tpl("common", prefs=prefs())


def lib_brief(name, keys, n=40):
    arr = jl(OP.library_path(name), []) or []
    out = []
    for e in arr[:n]:
        bits = [str(e.get(k)) for k in keys if e.get(k)]
        out.append(f"- {e.get('id', '')} " + "｜".join(b[:160] for b in bits))
    return "\n".join(out) or "（空）"


def packagings():
    out = []
    for f, _ in OP.packaging_preset_files():
        p = jl(f, {}) or {}
        out.append(f"{p.get('id', f.stem)}（{p.get('name', '')}：{(p.get('desc') or '')[:40]}；风格 {p.get('style_pack', '')}）")
    return "；".join(out)


def packaging(pid):
    return jl(OP.packaging_preset_path(pid), {}) or {}


def ref_text(cid, meta):
    """参考材料：采集来的笔记、对标库的拆解（标题、开头、结构、要点、正文前段）。"""
    out = []
    for r in meta.get("refs") or []:
        s = f"### 参考：{r.get('title', '')}（{r.get('author', '')}，{r.get('likes', '')}）\n链接：{r.get('url', '')}"
        bid = r.get("breakdown_id")
        b = jl(OP.BREAKDOWN / bid / "breakdown.json", {}) if bid else {}
        if b:
            for k, lab in (("title", "标题"), ("opening", "开头"), ("verdict", "一句话结论")):
                if b.get(k): s += f"\n{lab}：{json.dumps(b[k], ensure_ascii=False)[:800]}"
            if b.get("structure"): s += "\n结构：" + json.dumps([{x: st.get(x) for x in ("label", "summary", "technique", "start", "end") if st.get(x) is not None} for st in b["structure"]], ensure_ascii=False)[:2500]
            if b.get("script_template"): s += "\n同款脚本模板：" + str(b["script_template"])[:1500]
            ar = b.get("ai_report") or {}
            if ar.get("lead"): s += "\nAI 拆解结论：" + str(ar["lead"])[:600]
            if ar.get("script_template") and not b.get("script_template"): s += "\n同款脚本模板（AI 拆解）：" + str(ar["script_template"])[:2000]
            if b.get("parsed_text") and not r.get("content"): s += "\n正文 / 转写：" + str(b["parsed_text"])[:2500]
            if b.get("takeaways"): s += "\n值得学：" + json.dumps(b["takeaways"], ensure_ascii=False)[:1000]
            fit = jl(OP.BREAKDOWN / bid / "fit.json")
            if fit: s += "\n对标检测：" + json.dumps({k: fit.get(k) for k in ("verdict", "best", "bridge", "hook_example") if fit.get(k)}, ensure_ascii=False)[:800]
        if r.get("content"): s += "\n正文 / 转写：" + r["content"][:2500]
        out.append(s)
    return "\n\n".join(out) or "（没有参考帖子，按选题自己组织）"


def picks_text(cid):
    P = D.get_picks(cid)
    if not P: return "（没有指定，按内容自己挑）"
    return "\n".join(f"- {x['kind']}：{x.get('label') or x['title']}" + (f"（写成 {x['title']}）" if x.get("label") else "") for x in P)


_CACHE = {}


def guide_text():
    t = (ROOT / "motion/catalog/layout_guide.md").read_text(encoding="utf-8")
    parts = re.split(r"^## ", t, flags=re.M)
    keep = ("配画面的规矩", "意图 → 候选版式", "包装套装 → 版式调性", "剪映贴纸", "人物特效")
    return "\n".join("## " + p for p in parts if p.startswith(keep))[:40000]


ESSENTIAL_LAYOUTS = (
    "brand-outro", "chapter-bar", "bo-chapter", "boil-list", "brick-stack",
    "briefing-board", "collage-title", "frame-question", "manga-moment",
    "color-wipe", "data-blocks", "cycle", "anime-dash",
)


def _est_line_sec(text):
    """与 check_script.py 一致的口播时长估算（CPS = 4.6）。"""
    t = re.sub(r"[A-Za-z]+", "字", text or "")
    t = re.sub(r"[\s，。、！？!?,.：:；;“”\"'（）()—…\-·]", "", t)
    return round(max(1.5, len(t) / 4.6), 1)


def _layout_dur_map():
    if "layout_durs" in _CACHE: return _CACHE["layout_durs"]
    durs = {}
    L = ((OP.layout_catalog() or {}) or {}).get("layouts", [])
    try:
        tools_dir = str(ROOT / "motion" / "tools")
        if tools_dir not in sys.path: sys.path.insert(0, tools_dir)
        import render_motion as RM
        for l in L:
            nm = l["name"]
            try:
                durs[nm] = round(float(RM.duration_for(nm, {})), 1)
            except Exception:
                try:
                    dflt = {v["id"]: v.get("default") for v in (l.get("vars") or []) if isinstance(v, dict) and v.get("default") is not None}
                    durs[nm] = round(float(RM.duration_for(nm, dflt)), 1)
                except Exception:
                    pass
    except Exception:
        pass
    _CACHE["layout_durs"] = durs
    return durs


def _layout_entries():
    if "layout_entries" in _CACHE: return _CACHE["layout_entries"]
    L = ((OP.layout_catalog() or {}) or {}).get("layouts", [])
    U = ((OP.layout_usage() or {}) or {}).get("layouts", {})
    durs = _layout_dur_map()
    entries = {}
    for l in L:
        nm = l["name"]
        u = U.get(nm, {})
        dur = durs.get(nm)
        dur_tag = f" [约{dur:.1f}s]" if dur else ""
        vs = []
        for v in l.get("vars", []):
            d = str(v.get("default", ""))
            vs.append(f"{v['id']}={v.get('label', '')[:70]}" + (f"〔例 {d}〕" if 0 < len(d) <= 50 else ""))
        hid = [v.get("id") if isinstance(v, dict) else str(v) for v in l.get("hidden_vars", [])]
        entries[nm] = (
            f"- {nm}（{l.get('label', '')}）{dur_tag}{('：' + u['w'][:80]) if u.get('w') else ''}\n"
            f"  变量：" + "；".join(vs) + (f"；隐藏开关：{','.join(hid)}" if hid else "")
        )
    _CACHE["layout_entries"] = entries
    return entries


def layouts_text(only=None):
    entries = _layout_entries()
    if only:
        keep = [nm for nm in dict.fromkeys(only) if nm in entries]
        if keep:
            return "\n".join(entries[nm] for nm in keep)
    if "layouts" not in _CACHE:
        _CACHE["layouts"] = "\n".join(entries.values())
    return _CACHE["layouts"]


def styles_text():
    out = []
    for f in sorted((ROOT / "motion/styles").glob("*.css")):
        first = f.read_text(encoding="utf-8").split("\n", 1)[0]
        m = re.search(r"风格包：(.+?)\s*\(", first)
        out.append(f"{f.stem}（{m.group(1) if m else ''}）")
    return "、".join(out)


def sfx_text():
    t = (ROOT / "motion/catalog/layouts.md").read_text(encoding="utf-8")
    m = re.search(r"## 音效[^\n]*\n+(.+?)\n\n## ", t, re.S)
    return m.group(1).strip() if m else ""


def assets(kind):
    xs = D.downloaded_assets(kind)
    free = [x["title"] for x in xs if not x["vip"]]
    return "、".join(free) or "（没读到剪映素材目录）"


def title_presets_text(P=None):
    all_p = [x for x in (((OP.layout_catalog() or {}) or {}).get("title_presets") or []) if x not in ("重点词", "重点词·无动画")]
    dflt = ((P or {}).get("titles") or {}).get("preset") or ""
    if dflt and dflt in all_p:
        others = [x for x in all_p if x != dflt]
        return f"当前包装默认首选：「{dflt}」；其他可选：" + "、".join(others)
    return "、".join(all_p) or "撞色描边"


def huazi_text(limit=40):
    if "huazi" in _CACHE: return _CACHE["huazi"]
    xs = (jl(OP.catalog_path("jianying_assets.json"), {}) or {}).get("花字") or []
    out, seen = [], set()
    for x in xs:
        if x.get("vip"): continue
        t = x.get("title") or ""
        if not t or t != t.strip() or t in seen or not (3 <= len(t) <= 14): continue
        if not re.search(r"[\u4e00-\u9fff]", t) or re.search(r"[,，。!?！？]", t): continue
        seen.add(t); out.append(t)
        if len(out) >= limit: break
    _CACHE["huazi"] = "、".join(out) or "（没读到免费花字）"
    return _CACHE["huazi"]


def textanim_text(direction="in", limit=30):
    key = f"textanim_{direction}"
    if key in _CACHE: return _CACHE[key]
    xs = (jl(OP.catalog_path("jianying_assets.json"), {}) or {}).get("文字动画") or []
    prefer = (["弹入", "向上滑动", "向左擦除", "向右滑动", "复古打字机", "居中打字", "变色输入", "弹性伸缩", "弹簧", "冲屏位移", "开幕"]
              if direction == "in" else
              ["弹出", "向上滑动", "向上溶解", "向上擦除", "向左擦除", "向右缓出", "发光模糊", "弹性伸缩", "展开", "放大"])
    pool, seen = [], set()
    for x in xs:
        if x.get("vip") or x.get("dir") != direction: continue
        t = x.get("title") or ""
        if not t or t != t.strip() or t in seen or not (2 <= len(t) <= 10): continue
        if not re.search(r"[\u4e00-\u9fff]", t): continue
        seen.add(t); pool.append(t)
    ordered = [p for p in prefer if p in seen] + [p for p in pool if p not in set(prefer)]
    _CACHE[key] = "、".join(ordered[:limit]) or "（没读到免费文字动画）"
    return _CACHE[key]


def fx_for_director(P=None, record_mode="talking"):
    if record_mode == "tts":
        return "（当前为 tts 配音 + 素材模式，无真人出镜，禁止写 aroll_fx）"
    free_list = [x["title"] for x in D.downloaded_assets("人物特效") if not x["vip"]]
    free_set = set(free_list)
    af = (P or {}).get("aroll_fx")
    R = jl(ROOT / "engine/presets/aroll_fx_rules.json", {}) or {}
    cand = []
    if isinstance(af, dict):
        if af.get("opening"): cand.append(af["opening"])
        cand.extend(af.get("only") or [])
    cand.extend(r[1] for r in (R.get("rules") or []) if isinstance(r, list) and len(r) >= 2)
    curated = list(dict.fromkeys(x for x in cand if x and (not free_set or x in free_set)))
    if not curated:
        curated = free_list[:20]
    prefix = "（当前包装默认关闭人物特效，非强情绪句不写）可选：" if af == "off" else "按当前包装气质精选："
    return (prefix + "、".join(curated)) if curated else "（没读到剪映人物特效）"


def plan_layouts_for_director(lines, P=None, job=None, already_used=(), return_picked=False):
    """接入动效决策库（24 类意图 + 包装调性 + 防撞轮换 + 时长预算过滤）：批量预判每句表达意图与不截断的候选版式。"""
    import pipeline as PL
    target = [l for l in (lines or []) if (l.get("text") or "").strip() not in ("", "—", "-") and l.get("role") != "outro"]
    if not target:
        return ("（无需要判定版式的句子）", set()) if return_picked else "（无需要判定版式的句子）"
    lib = PL._motion_decision_lib()
    if not lib.get("intents"):
        return ("（未读到动效决策库，按上方版式指南挑选）", set()) if return_picked else "（未读到动效决策库，按上方版式指南挑选）"
    if job is not None:
        job["progress"] = "AI 按 24 类意图与时长预算判定逐句版式"
    tones = list((P or {}).get("layout_tones") or [])
    durs = _layout_dur_map()
    intents_brief = "\n".join(f"- {it['id']}（{it['name']}）：{it.get('signal', '')}" for it in lib["intents"])
    lines_brief = "\n".join(
        f"{l['id']}（约{_est_line_sec(l.get('text', ''))}s）[{l.get('role') or 'point'}]：{l.get('text', '')}"
        + (f"（划重点：{'、'.join(l['marks'])}）" if l.get("marks") else "")
        + (f"（录屏需求：{l['screen_need']}）" if l.get("screen_need") else "")
        for l in target
    )
    sys_msg = "你是短视频动效导演，负责按 24 类意图决策库为口播稿逐句判定表达意图与最适合的画面类型。只输出 JSON。"
    user_msg = (
        "请为下面每一句口播判定最贴合的表达意图，供后续从动效决策库匹配版式。\n"
        + (f"【当前包装偏好调性】{'、'.join(tones)}\n" if tones else "")
        + "\n【24 类表达意图（intent 必须精确填 id）】\n" + intents_brief
        + "\n\n【待判定口播句】\n" + lines_brief
        + '\n\n只输出 JSON：{"items": [{"id": "L1", "intent": "意图id", "secondary": "次意图id或空字符串", "suit": "layout|broll|screen|aroll"}]}。'
        + "\n要求：每句一条；有数字、对比、步骤、清单、框架、金句、概念定义、拆解的句子 suit 优先标 layout；纯情绪/场景/过渡句标 broll 或 aroll；有录屏需求的标 screen。"
    )
    try:
        r = ai.chat_json("motion", sys_msg, user_msg, max_tokens=4000)
    except Exception:
        fb = "（本次逐句意图预判未完成，请按上方版式指南与包装调性自主挑选多样版式）"
        return (fb, set()) if return_picked else fb
    rev = {it["name"]: it["id"] for it in lib["intents"]}
    by_id = {x.get("id"): x for x in (r.get("items") or []) if isinstance(x, dict) and x.get("id")}
    counts = {}
    for nm in (already_used or ()):
        if nm: counts[nm] = counts.get(nm, 0) + 1
    recent, rows, picked = [], [], set()
    for l in target:
        it_raw = by_id.get(l["id"]) or {}
        iid = (it_raw.get("intent") or "").strip()
        if iid not in lib["by_intent"]: iid = rev.get(iid, "")
        if not iid: continue
        sid = (it_raw.get("secondary") or "").strip()
        if sid not in lib["by_intent"]: sid = rev.get(sid, "")
        if sid == iid: sid = ""
        suit = (it_raw.get("suit") or "layout").strip()
        have = _est_line_sec(l.get("text", ""))
        avoid = set(recent[-2:]) | {nm for nm, c in counts.items() if c >= 2}
        raw_recs = PL._rank_motion_candidates(lib, iid, sid, tones=tones, avoid=avoid, limit=10)
        if not raw_recs: continue
        fit = [c for c in raw_recs if durs.get(c["name"], 3.5) <= have + 1.0]
        recs = fit[:3] if fit else sorted(raw_recs, key=lambda c: durs.get(c["name"], 4.0))[:3]
        top = recs[0]["name"]
        if suit == "layout":
            recent.append(top)
            counts[top] = counts.get(top, 0) + 1
        for c in recs:
            picked.add(c["name"])
        iname = lib["iname"].get(iid, iid)
        if sid: iname += "+" + lib["iname"].get(sid, sid)
        cand_parts = []
        for c in recs:
            d_val = durs.get(c["name"])
            if d_val is not None:
                warn = "⚠️略长需精简条目" if d_val > have + 1.2 else ""
                cand_parts.append(f"{c['name']}({c['label']}, 约{d_val:.1f}s{warn})")
            else:
                cand_parts.append(f"{c['name']}({c['label']})")
        rows.append(f"- {l['id']}（约{have:.1f}s）[{iname} · 建议 {suit}] → 候选版式：{' / '.join(cand_parts)}")
    text = "\n".join(rows) or "（按上方版式指南与包装调性挑选多样版式）"
    return (text, picked) if return_picked else text


def sample_text(record_mode="talking"):
    """按录制模式返回精简黄金范例（示范 edit_design、短版式防截断、多元 kw_fx 动效、title 与 sfx 配合）。"""
    if record_mode == "tts":
        return json.dumps({
            "record_mode": "tts",
            "edit_design": {"key_line": "L4", "why": "核心反常识结论句，用精简版式+花字给全片最强落点", "arc": "痛点共鸣 → 破除误区 → 动作拆解", "plain_lines": ["L3", "L5"]},
            "lines": [
                {"id": "L1", "role": "hook", "text": "每天刷手机停不下来，真不是你意志力差。", "visual": {"type": "broll", "query": "person scrolling phone night bed", "alt": ["hand holding smartphone dark"], "zh": "深夜躺在床上刷手机特写", "title": {"text": "刷手机停不下来？", "preset": "杏桃圆体"}}, "sfx": ["嗖"], "sfx_reason": "开场大字弹入"},
                {"id": "L2", "role": "point", "chapter": 1, "text": "我把桌面最上瘾的 App 删掉，打开次数直接降了 70%。", "visual": {"type": "layout", "layout": "data-blocks", "data": {"title": "删掉入口", "items": [{"label": "打开次数", "value": "-70%"}, {"label": "靠什么", "value": "改环境"}]}}, "kw_fx": {"70%": {"huazi": "可爱粉黄色立体花字", "anim_in": "弹入", "anim_out": "弹出"}}, "transition": "上下翻页", "sfx": ["叮叮"], "sfx_reason": "关键降幅数字出现"},
                {"id": "L3", "role": "point", "text": "你以为会很不方便，其实网页版照样能用。", "visual": {"type": "broll", "query": "typing laptop browser desk", "alt": ["working on laptop coffee"], "zh": "电脑浏览器打开网页操作"}},
                {"id": "L4", "role": "summary", "text": "多这一步登录，就够你把冲动冷静下来。", "visual": {"type": "layout", "layout": "frame-question", "data": {"question": "多一步登录", "answer": "冲动自然降温"}}, "kw_fx": {"冷静下来": {"huazi": "半透明清新粉色花字", "anim_in": "向上滑动", "anim_out": "向上溶解"}}, "sfx": ["Ding，可爱提示音"], "sfx_reason": "重点句落定"},
                {"id": "L5", "role": "cta", "text": "今晚先删掉一个最耗时间的 App，回来告诉我。", "visual": {"type": "broll", "query": "putting phone face down table", "alt": ["minimal desk clean phone"], "zh": "把手机扣在桌上", "title": {"text": "今晚先删一个", "preset": "杏桃圆体"}}, "transition": "叠化"},
                {"id": "L6", "role": "outro", "text": "—", "visual": {"type": "layout", "layout": "brand-outro", "data": {"brand": "你的账号名", "tag": "AI 工作流", "slogan": "把好方法用进每天"}}}
            ]
        }, ensure_ascii=False, indent=1)
    if record_mode == "screencast":
        return json.dumps({
            "record_mode": "screencast",
            "edit_design": {"key_line": "L3", "why": "核心效率对比句，用短版式承接录屏操作后的结果冲击", "arc": "演示痛点 → 操作解法 → 结果收口", "plain_lines": ["L2", "L4"]},
            "lines": [
                {"id": "L1", "role": "hook", "text": "别再手动一条条整理资料了，我用这个模板 3 分钟搞定。", "visual": {"type": "screen", "need": "录屏 A：展示一键生成整理结果", "annotate": "spotlight", "title": {"text": "3 分钟一键整理", "preset": "瑞士红条"}}, "kw_fx": {"3 分钟": {"huazi": "卡通动漫黄色花字", "anim_in": "弹性伸缩", "anim_out": "弹出"}}, "sfx": ["叮叮"], "sfx_reason": "开场数字强调"},
                {"id": "L2", "role": "demo", "chapter": 1, "text": "点右上角导入，把文件夹直接拖进来就行。", "visual": {"type": "screen", "need": "录屏 A：拖拽文件夹导入", "annotate": "redpen"}, "sfx": ["鼠标单击"], "sfx_reason": "配合点击操作"},
                {"id": "L3", "role": "summary", "text": "以前整理两小时，现在点一下直接出成稿。", "visual": {"type": "layout", "layout": "boil-list", "data": {"title": "前后耗时", "items": ["以前：手动 2 小时", "现在：一键 3 分钟"]}}, "kw_fx": {"直接出成稿": {"huazi": "动态蓝色花字", "anim_in": "向左擦除", "anim_out": "向右缓出"}}, "transition": "向左擦除"},
                {"id": "L4", "role": "cta", "text": "完整配置放好了，你平时最烦整理哪类文件？", "visual": {"type": "screen", "need": "录屏 A：停在最终目录页", "title": {"text": "最烦整理哪类文件？", "preset": "瑞士红条"}}, "transition": "叠化"},
                {"id": "L5", "role": "outro", "text": "—", "visual": {"type": "layout", "layout": "brand-outro", "data": {"brand": "你的账号名", "tag": "AI 工作流", "slogan": "把好方法用进每天"}}}
            ]
        }, ensure_ascii=False, indent=1)
    return json.dumps({
        "record_mode": "talking",
        "edit_design": {"key_line": "L3", "why": "全片最反直觉的核心观点，用短版式+花字拉出视觉峰值", "arc": "戳痛点 → 抛观点 → 行动收尾", "plain_lines": ["L2", "L4"]},
        "lines": [
            {"id": "L1", "role": "hook", "text": "很多人做年度计划，写完第一周就彻底翻篇了。", "visual": {"type": "aroll", "title": {"text": "计划第一周就废？", "preset": "撞色描边"}}, "aroll_fx": "灵机一动", "sfx": ["嗖"], "sfx_reason": "开场大字弹入"},
            {"id": "L2", "role": "pain", "text": "不是你不自律，是清单里塞了太多根本排不进日程的事。", "visual": {"type": "aroll"}},
            {"id": "L3", "role": "point", "chapter": 1, "text": "今年换个顺序：先写 3 件今年坚决不做的事。", "visual": {"type": "layout", "layout": "brick-stack", "data": {"title": "先写不做的 3 件事", "items": ["不追新工具", "不囤新课", "不接杂单"]}}, "kw_fx": {"坚决不做": {"huazi": "可爱淡黄色花字", "anim_in": "复古打字机", "anim_out": "向上溶解"}}, "transition": "上下翻页", "sfx": ["Ding，可爱提示音"], "sfx_reason": "核心方法出现"},
            {"id": "L4", "role": "cta", "text": "你今年最想砍掉哪件事？评论区写下来。", "visual": {"type": "aroll", "title": {"text": "今年先砍哪件事？", "preset": "撞色描边"}}, "transition": "叠化"},
            {"id": "L5", "role": "outro", "text": "—", "visual": {"type": "layout", "layout": "brand-outro", "data": {"brand": "你的账号名", "tag": "AI 工作流", "slogan": "把好方法用进每天"}}}
        ]
    }, ensure_ascii=False, indent=1)


# ---------------- 标题去重（12-17：规则在 prompts/voice.md 的「标题规则」） ----------------
RECENT_NOTE = ("\n\n## 最近几篇用过的标题（去重用：同一种打法、开头 3 个字不连续两篇相同；"
               "和它们连续相同 6 个字以上就换一句）\n")


def recent_titles(cid, n=5):
    """最近几篇（不含本篇）用过的标题，最近的在前：[{"card": 卡片编号, "opts": [(标题, 打法), …]}]。
    按口播稿 / 导演稿的修改时间排（批量改卡片资料不影响顺序）。读不到返回 None，不影响生成。"""
    try:
        if not SCRIPTS.exists(): return []
        def born(d):
            f = next((d / x for x in ("voice.json", "script.json") if (d / x).exists()), None)
            try: return f.stat().st_mtime if f else 0
            except OSError: return 0
        ds = [d for d in SCRIPTS.iterdir() if d.is_dir() and d.name != cid and not d.name.startswith(("_", "."))]
        rows = []
        for d in sorted(ds, key=born, reverse=True)[:n]:
            v = jl(d / "voice.json") or jl(d / "script.json") or {}
            opts = [((t.get("text") or t.get("title"), str(t.get("formula") or "").split("：")[0][:24]) if isinstance(t, dict) else (str(t), ""))
                    for t in (v.get("title_options") or [])]
            opts = [(a, b) for a, b in opts if a]
            if opts: rows.append({"card": d.name.split("_")[0], "opts": opts})
        return rows
    except Exception:
        return None


def recent_titles_text(cid, n=5):
    """拼给模型做去重的一段话。"""
    recent = recent_titles(cid, n)
    if recent is None: return "（读不到最近几篇，不用比）"
    rows = []
    for r in recent:
        (t0, f0), alts = r["opts"][0], "、".join(f"「{a}」" for a, _ in r["opts"][1:4])
        rows.append(f"- {r['card']}｜首选「{t0}」" + (f"（{f0}）" if f0 else "") + (f"｜备选：{alts}" if alts else ""))
    return "\n".join(rows) or "（还没有别的稿子）"


def title_rules_text():
    """voice.md 里「标题规则」一节 + 文末的自查清单（改标题时带给模型；那边改了规则这里自动跟着）。"""
    t = (PROMPTS / "voice.md").read_text(encoding="utf-8")
    parts = [m.group(0).strip() for m in re.finditer(r"^## (?:标题规则|出 JSON 之前).*?(?=^## |\Z)", t, re.S | re.M)]
    return "\n\n".join(parts)


# ---------------- 标题自检（12-17：规则在 titlecheck.py，和 voice.md「标题规则」是一套） ----------------
TITLE_FIX_ROUNDS = 2   # 自检有必须改的：带着问题清单让模型只重起标题，最多这么多轮


def title_examples():
    """自检用的素材库示例句：[(编号, 示例句, 去掉占位的骨架)]。"""
    out = []
    for e in jl(OP.library_path("title_formulas"), []) or []:
        ex, pat = str(e.get("example") or ""), str(e.get("pattern") or "")
        if e.get("id") and ex: out.append((str(e["id"]), ex, re.sub(r"[{｛][^}｝]*[}｝]", "", pat)))
    return out


def check_titles(cid, v, mode="rebuild"):
    """程序自检标题和封面大字（不调模型、不改文件）。返回存进 voice.json 的摘要：ok / bad（必须改）/ warn（提醒）。"""
    try:
        import titlecheck as TC
        recent = [(r["card"], [a for a, _ in r["opts"]], r["opts"][0][1]) for r in (recent_titles(cid) or [])]
        return TC.summarise(TC.check_titles(v, title_examples(), recent, mode))
    except Exception as e:
        return {"ok": True, "bad": [], "warn": [], "error": f"标题自检没跑成：{e}"}


def recheck_titles(cid):
    """稿纸上改了标题以后手动再查一次。"""
    v = get_voice(cid)
    if not v: raise ValueError("还没有口播稿")
    v["title_check"] = check_titles(cid, v, v.get("mode") or "rebuild")
    wj(voice_path(cid), v)
    return {"ok": True, "title_check": v["title_check"]}


def title_fix_prompt(cid, v, bad):
    tt = lambda t: (t.get("text") or t.get("title") or "").strip() if isinstance(t, dict) else str(t or "").strip()
    opts = "\n".join(f"{i}. 「{tt(t)}」" + (f"（打法：{t.get('formula')}）" if isinstance(t, dict) and t.get("formula") else "")
                     for i, t in enumerate(v.get("title_options") or [], 1))
    lines = "\n".join(str(l.get("text") or "") for l in (v.get("lines") or []) if isinstance(l, dict))[:6000]
    import titlecheck as TC
    big = " / ".join(TC.cover_big(v)) or "（没有）"
    return (f"## 标题规则（按这个来）\n{title_rules_text()}{RECENT_NOTE}{recent_titles_text(cid)}\n\n"
            f"## 这篇口播稿（标题里的数字和说法都要来自它）\n{lines}\n\n"
            f"## 现在的标题（没过程序自检）\n{opts or '（没有）'}\n封面大字：{big}\n\n"
            "## 自检没过的地方（每一条都要解决）\n" + "\n".join(f"- {b}" for b in bad) + "\n\n"
            '只输出一个 JSON 对象：{"title_options": [{"text": "首选标题", "formula": "打法名：一句结构说明"}, {"text": "备选 1", "formula": "…"}, '
            '{"text": "备选 2", "formula": "…"}], "cover": {"text": {"big": ["第一行", "第二行"]}}}。'
            "三条标题各用一种打法，封面大字最多两行、每行不超过 8 个字。")


def fix_titles(job, cid, v, mode, force=False):
    """口播稿出来以后跑自检：有必须改的就带着问题清单让模型只重起标题和封面大字，最多 TITLE_FIX_ROUNDS 轮。
    口播句子不动。返回存进 voice.json 的摘要（rounds = 重起了几次）。
    force=True（稿纸上点了「重起标题」）：第一轮不管过没过都先换一批，换完还没过照常再重起。"""
    for rnd in range(TITLE_FIX_ROUNDS + 1):
        s = check_titles(cid, v, mode)
        if s.get("error") or rnd == TITLE_FIX_ROUNDS or (s["ok"] and not force):
            s["rounds"] = rnd
            return s
        bad = list(s["bad"]) + (["自检都过了。这次是作者自己想换一批：三条都换一个方向重起，不要沿用现在这三条的说法"] if s["ok"] else [])
        job["progress"] = "让 AI 按标题规则换一批" if force else f"标题自检没过，让模型重起标题（第 {rnd + 1} 次）"
        force = False
        try:
            fix = ai.chat_json("titles", "你是资深短视频编导，只输出 JSON。", title_fix_prompt(cid, v, bad),
                               on_text=lambda t: job.__setitem__("text", t))
        except ai.AIError as e:
            s["error"] = f"重起标题失败：{e}"; s["rounds"] = rnd
            return s
        opts = fix.get("title_options") if isinstance(fix, dict) else None
        if isinstance(opts, list) and opts: v["title_options"] = opts
        cov = fix.get("cover") if isinstance(fix, dict) else None
        if isinstance(cov, dict): v["cover"] = {**(v.get("cover") or {}), **cov}


def regen_titles(job, cid):
    """稿纸上点「重起标题」：让模型按标题规则换一批标题和封面大字（口播句子不动），出来再自检，没过继续重起。
    旧的标题连同整份口播稿备份成 voice.<时间>.json。"""
    v = get_voice(cid)
    if not v: raise ValueError("还没有口播稿")
    job["progress"] = "让 AI 按标题规则换一批"
    wj(cdir(cid) / f"voice.{time.strftime('%m%d-%H%M%S')}.json", v)
    s = fix_titles(job, cid, v, v.get("mode") or "rebuild", force=True)
    if s.get("error") and not s.get("rounds"): raise ValueError(s["error"])   # 第一次就没换成：什么都没改，直接报错
    v["title_check"] = s
    wj(voice_path(cid), v)
    log(cid, {"task": "titles", "rounds": s.get("rounds", 0), "ok": s.get("ok")})
    return {"title_check": s}


# ---------------- 口播稿 ----------------
def voice_path(cid): return cdir(cid) / "voice.json"


def get_voice(cid): return jl(voice_path(cid))


def gen_voice(job, cid, extra=""):
    d = cdir(cid); meta = jl(d / "draft.json", {}) or {}
    mode = INTENT_MODE.get(meta.get("intent"), "rebuild")
    plat = meta.get("platform") or ["小红书", "抖音", "B站"]
    job["progress"] = "整理参考材料"
    raw_dur = str(meta.get("duration") or "").strip()
    dur_text = "不限（按内容自然节奏展开，不硬凑或硬压字数）" if raw_dur in ("", "auto", "不限") else f"{raw_dur} 秒（按每秒约 4.6 字估算字数）"
    prompt = tpl("voice", common=common(), topic=meta.get("topic") or cid, note=meta.get("note") or "（无）", mode_desc=MODE_DESC[mode],
                 platform="、".join(plat) if isinstance(plat, list) else str(plat), aspect=meta.get("aspect") or "9x16（竖版，没说就按竖版）",
                 duration=dur_text, record_mode=meta.get("record_mode") or "talking（没说就按这个）",
                 extra=("- 作者这次特别要求：" + extra) if extra else "", refs=ref_text(cid, meta),
                 lib_T=lib_brief("title_formulas", ["pattern", "use", "example"] if mode in ("replicate", "derive") else ["use"]),   # 12-17 非复刻 / 二创只给「什么时候用」：递了示例句和句式，模型会照抄、换词照填
                 lib_O=lib_brief("opening_patterns", ["pattern", "short_version", "first_line_template"]),
                 lib_S=lib_brief("structures", ["name", "topic_types"]), packagings=packagings()) + RECENT_NOTE + recent_titles_text(cid)   # 12-17 标题去重：带上最近几篇的标题
    job["progress"] = "AI 正在写口播稿"
    v = ai.chat_json("voice", "你是资深短视频编导，只输出 JSON。", prompt, on_text=lambda t: job.__setitem__("text", t))
    if not isinstance(v.get("lines"), list) or not v["lines"]: raise ai.AIError("模型没写出口播句子，点「重新生成」再试")
    for i, l in enumerate(v["lines"], 1):
        l["id"] = l.get("id") or f"L{i}"; l["text"] = (l.get("text") or "").strip()
    norm_chapters(v)   # 12-15：章节名 → 序号、只留每章第一句（模型常写成名字，检查和剪辑都过不了）
    v.update(mode=mode, platform=plat, aspect=meta.get("aspect") or v.get("aspect") or "9x16", record_mode=meta.get("record_mode") or v.get("record_mode") or "talking", generated_at=time.strftime("%Y-%m-%d %H:%M"), confirmed_at=None)
    job["progress"] = "标题自检"
    v["title_check"] = fix_titles(job, cid, v, mode)   # 12-17：程序查标题和封面大字，有必须改的就让模型只重起标题
    old = get_voice(cid)
    if old: wj(d / f"voice.{time.strftime('%m%d-%H%M%S')}.json", old)
    wj(voice_path(cid), v)
    D.save_meta(cid, {"claimed": "工作台 AI"}) if not meta.get("claimed") else None
    log(cid, {"task": "voice", "lines": len(v["lines"]), "title_rounds": v["title_check"].get("rounds", 0)})
    return {"lines": len(v["lines"]), "title_check": v["title_check"]}


def lid_in(vl, marks): return vl["id"] in marks


def director_library():
    """导演稿页右边的素材库：拖到句子上就写进导演稿。"""
    sfx = [x.strip() for x in re.split(r"[、\n]", sfx_text()) if x.strip()]
    L = ((OP.layout_catalog() or {}) or {}).get("layouts", [])
    U = ((OP.layout_usage() or {}) or {}).get("layouts", {})
    A = jl(OP.catalog_path("jianying_assets.json"), {}) or {}
    R = jl(ROOT / "engine/presets/sticker_rules.json", {}) or {}   # 贴纸：自动贴纸规则里用到的（都是常用、已验证能用的）
    stk = [{"title": n} for c in R.get("categories", []) for n in (c.get("pick") or {}).values()]
    return {"sfx": list(dict.fromkeys(sfx)),
            "transition": [x["title"] for x in D.downloaded_assets("转场") if not x["vip"]],
            "fx": [x["title"] for x in D.downloaded_assets("人物特效") if not x["vip"]],
            "sticker": list(dict.fromkeys(x["title"] for x in stk if x.get("title"))),
            "layout": [{"name": l["name"], "label": l.get("label") or l["name"], "use": (U.get(l["name"]) or {}).get("w") or ""} for l in L]}


def save_voice(cid, b):
    """作者在页面上改口播句：before / after 记进修改记录（以后学偏好用）。也可以改标题、开头等顶层字段。"""
    d = cdir(cid); v = get_voice(cid)
    if not v: raise ValueError("还没有口播稿")
    by = {l["id"]: l for l in v["lines"]}; changed = []
    for ch in b.get("changes") or []:
        l = by.get(ch.get("id")); new = (ch.get("after") or "").strip()
        if not l or not new or l["text"] == new: continue
        changed.append({"id": l["id"], "before": l["text"], "after": new, "role": l.get("role")}); l["text"] = new
    for k in ("title_options", "chapters", "packaging_preset", "record_mode"):
        if k in b: v[k] = b[k]
    if "title_options" in b: v["title_check"] = check_titles(cid, v, v.get("mode") or "rebuild")   # 12-17：改了标题就重新自检
    marks = b.get("marks")   # 12-11 作者在稿纸上「划重点」：{句号: [词]}；同时并进 keywords（字幕高亮），导演稿会把它放上屏幕
    if isinstance(marks, dict):
        for lid, ws in marks.items():
            l = by.get(lid)
            if not l: continue
            old = set(l.get("marks") or []); ws = [w for w in dict.fromkeys(ws or []) if w and w in l["text"]]
            kw = [k for k in (l.get("keywords") or []) if k not in old or k in ws]
            l["marks"] = ws; l["keywords"] = list(dict.fromkeys(kw + ws))
            if not ws: l.pop("marks")
        sf = d / "script.json"; sc = jl(sf)   # 已有导演稿：重点同步过去，字幕马上能高亮
        if sc and sc.get("lines"):
            for l in sc["lines"]:
                vl = by.get(l["id"])
                if vl and lid_in(vl, marks): l["marks"] = vl.get("marks") or []; l["keywords"] = vl.get("keywords") or l.get("keywords")
            wj(sf, sc)
    if b.get("delete"): v["lines"] = [l for l in v["lines"] if l["id"] not in set(b["delete"])]
    if b.get("insert_after"):
        i = next((n for n, l in enumerate(v["lines"]) if l["id"] == b["insert_after"]), len(v["lines"]) - 1)
        nid = "L" + str(max(int(re.sub(r"\D", "", l["id"]) or 0) for l in v["lines"]) + 1)
        v["lines"].insert(i + 1, {"id": nid, "role": b.get("role") or "point", "text": b.get("text") or "（新句子）"})
    if changed and v.get("confirmed_at"): v["confirmed_at"] = None   # 改了就要重新确认
    wj(voice_path(cid), v)
    if changed:
        with D.FEED.open("a", encoding="utf-8") as fh:
            for c in changed:
                fh.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M"), "card": cid, "topic": v.get("topic") or cid, "platform": "口播稿",
                                     "field": f"{c['id']}（{c['role'] or ''}）", "before": c["before"], "after": c["after"], "done": False}, ensure_ascii=False) + "\n")
    return {"ok": True, "changed": len(changed), "voice": v}


def confirm_voice(cid):
    v = get_voice(cid)
    if not v: raise ValueError("还没有口播稿")
    v["confirmed_at"] = time.strftime("%Y-%m-%d %H:%M"); wj(voice_path(cid), v)
    return {"ok": True}


def revise_voice(job, cid, instruction, ids=None):
    v = get_voice(cid)
    if not v: raise ai.AIError("还没有口播稿")
    scope = f"只改这几句：{'、'.join(ids)}" if ids else "改动范围由你按要求判断"
    prompt = tpl("revise", common=common(), voice=json.dumps(v, ensure_ascii=False), instruction=instruction, scope=scope)
    if re.search(r"标题|封面", instruction):   # 12-17 这次是在改标题 / 封面：带上标题规则和最近几篇
        prompt += "\n\n## 标题规则（这次改标题 / 封面，按这个来）\n" + title_rules_text() + RECENT_NOTE + recent_titles_text(cid)
    job["progress"] = "AI 正在改"
    nv = ai.chat_json("revise", "你是资深短视频编导，只输出 JSON。", prompt, on_text=lambda t: job.__setitem__("text", t))
    if not nv.get("lines"): raise ai.AIError("改稿结果没有句子")
    norm_chapters(nv)   # 12-15：改稿后章节同样归一化
    wj(cdir(cid) / f"voice.{time.strftime('%m%d-%H%M%S')}.json", v)
    for k in ("mode", "platform", "aspect", "record_mode", "generated_at"): nv.setdefault(k, v.get(k))
    nv["confirmed_at"] = None; nv["revised"] = instruction
    nv.setdefault("title_check", v.get("title_check"))
    if re.search(r"标题|封面", instruction): nv["title_check"] = check_titles(cid, nv, nv.get("mode") or v.get("mode") or "rebuild")   # 12-17：改的是标题 / 封面，重新自检
    wj(voice_path(cid), nv)
    log(cid, {"task": "revise", "instruction": instruction})
    return {"lines": len(nv["lines"]), "title_check": nv.get("title_check")}


# ---------------- 导演稿 ----------------
def run_check(path):
    r = subprocess.run([sys.executable, str(ROOT / "motion/tools/check_script.py"), str(path), "--prompter"], cwd=str(ROOT), capture_output=True, text=True, timeout=180)
    out = (r.stdout + r.stderr).strip()
    errs = [ln for ln in out.splitlines() if ln.startswith("✗")]
    warns = [ln for ln in out.splitlines() if ln.startswith("△") and "画面预览" not in ln]
    return out, errs, warns


def norm_chapters(v):
    """12-15 口播稿 chapter 归一化：模型常把章节名（字符串）写进 chapter 且每句都写，检查和 pipeline 的 int() 都要序号。
    这里统一改成 1 开始的序号、只留每章第一句；chapters 没写时按句子上出现的名字顺序补齐。"""
    lines = v.get("lines") or []
    chs = [str(x).strip() for x in (v.get("chapters") or []) if str(x).strip()]
    ints = [l.get("chapter") for l in lines if isinstance(l.get("chapter"), int)]
    if not chs and ints:
        chs = [f"第{i}章" for i in range(1, max(ints) + 1)]; v["chapters"] = chs
    if not chs:
        names = [str(l.get("chapter")).strip() for l in lines if isinstance(l.get("chapter"), str) and str(l.get("chapter")).strip()]
        chs = list(dict.fromkeys(names))
        if chs: v["chapters"] = chs

    def _idx(x):
        if x is None or isinstance(x, bool): return None
        if isinstance(x, int): return x
        s = str(x).strip()
        if s.isdigit(): return int(s)
        for i, c in enumerate(chs, 1):
            if s == c or s in c or c in s: return i
        return None
    seen = set()
    for l in lines:
        n = _idx(l.get("chapter"))
        if chs and isinstance(n, int) and 1 <= n <= len(chs) and n not in seen:
            l["chapter"] = n; seen.add(n)
        else:
            l.pop("chapter", None)
    return v


def _merge_voice(sc, v, cid, meta):
    """导演稿的 id / text / chapter 以确认过的口播稿为准，模型改了也改回来；顶层基本信息补齐。"""
    norm_chapters(v)   # 12-15：老口播稿里 chapter 可能还是章节名，先归一化再带进导演稿
    by = {l["id"]: l for l in sc.get("lines") or []}
    lines = []
    for vl in v["lines"]:
        l = by.get(vl["id"]) or {"id": vl["id"], "role": vl.get("role"), "visual": {"type": "aroll"}}
        l["text"] = vl["text"]; l["role"] = l.get("role") or vl.get("role")
        if vl.get("chapter"): l["chapter"] = vl["chapter"]
        else: l.pop("chapter", None)
        for k in ("keywords", "emotion"):
            if vl.get(k) and not l.get(k): l[k] = vl[k]
        if vl.get("marks"):   # 作者划的重点：一定带上，并保证在 keywords 里
            l["marks"] = vl["marks"]; l["keywords"] = list(dict.fromkeys((l.get("keywords") or []) + vl["marks"]))
        else: l.pop("marks", None)
        if isinstance(l.get("kw_fx"), dict):
            clean_kw = {w: fx for w, fx in l["kw_fx"].items()
                        if isinstance(w, str) and w and w in l["text"] and isinstance(fx, dict)
                        and any(fx.get(k) for k in ("huazi", "anim_in", "anim_loop", "anim_out"))}
            if clean_kw:
                l["kw_fx"] = clean_kw
                l["keywords"] = list(dict.fromkeys((l.get("keywords") or []) + list(clean_kw.keys())))
            else:
                l.pop("kw_fx", None)
        if isinstance(l.get("sfx"), str):
            s = l["sfx"].strip()
            l["sfx"] = [x.strip() for x in re.split(r"[、,，]+", s) if x.strip()] if s else []
            if not l["sfx"]: l.pop("sfx", None)
        lines.append(l)
    sc["lines"] = lines
    sc["id"] = cid
    for k in ("topic", "topic_type", "title_options", "opening", "cover", "chapters", "structure", "opening_pattern", "library_used", "materials_needed", "target_duration", "record_mode", "packaging_preset"):
        if v.get(k) and not sc.get(k): sc[k] = v[k]
    sc["chapters"] = v.get("chapters") or sc.get("chapters") or []
    sc["mode"] = v.get("mode") or sc.get("mode") or "rebuild"
    sc["aspect"] = meta.get("aspect") or v.get("aspect") or sc.get("aspect") or "9x16"
    sc["record_mode"] = meta.get("record_mode") or v.get("record_mode") or sc.get("record_mode") or "talking"
    if sc["record_mode"] == "tts":
        for l in sc["lines"]: l.pop("aroll_fx", None); l.pop("camera", None)
    sc["platform"] = meta.get("platform") or v.get("platform") or sc.get("platform")
    sc["voice"] = "rae"
    if v.get("facts_to_check") and not sc.get("facts_checked"):
        sc["facts_checked"] = "待作者核实：" + "；".join(v["facts_to_check"]) + "。录制前请对照自己的界面再确认。"
    for r in meta.get("refs") or []:
        if r.get("breakdown_id") and sc["mode"] == "replicate": sc["ref"] = f"breakdown/{r['breakdown_id']}"
    return sc


def broll_rule():   # 12-11 素材站 B-roll：按设置里的密度决定配几句
    try:
        import media as MD
        c = MD.config(); ready = MD.public_config()["ready"]
    except Exception:
        return "素材站还没接好，broll 全片最多 2 句。"
    if not ready: return "素材站 Key 还没填，broll 全片最多 2 句（填好 Key 后才会真的配上，没配上时显示口播画面）。"
    return f"素材密度「{c.get('density', '中')}」：{MD.DENSITY.get(c.get('density', '中'), '')}；同一类画面不要连续 3 句都是 broll。"


def gen_director(job, cid):
    d = cdir(cid); meta = jl(d / "draft.json", {}) or {}
    v = get_voice(cid)
    if not v: raise ai.AIError("先生成并确认口播稿")
    pk = v.get("packaging_preset") or "default"; P = packaging(pk)
    style = next((x["title"] for x in D.get_picks(cid) if x["kind"] == "风格包"), None) or P.get("style_pack") or ""
    rm = meta.get("record_mode") or v.get("record_mode") or "talking"
    job["progress"] = "整理版式、素材"
    layout_plan, picked_layouts = plan_layouts_for_director(v.get("lines") or [], P, job=job, return_picked=True)
    user_picks = [x["title"] for x in D.get_picks(cid) if x.get("kind") == "版式"]
    only_layouts = (picked_layouts | set(ESSENTIAL_LAYOUTS) | set(user_picks)) if picked_layouts else None
    prompt = tpl("director", common=common(), voice=json.dumps({k: v.get(k) for k in ("topic", "chapters", "lines", "title_options", "opening", "cover", "materials_needed")}, ensure_ascii=False),
                 aspect=v.get("aspect") or "9x16", platform="、".join(v.get("platform") or []) if isinstance(v.get("platform"), list) else str(v.get("platform")),
                 packaging=f"{pk}（{P.get('name', '')}）", style_pack=style or "按包装默认", record_mode=rm,
                 picks=picks_text(cid), guide=guide_text(), layouts=layouts_text(only=only_layouts), styles=styles_text(),
                 title_presets=title_presets_text(P), huazi=huazi_text(), textanim_in=textanim_text("in"), textanim_out=textanim_text("out"),
                 sfx=sfx_text(), transitions=assets("转场"), fx=fx_for_director(P, rm), layout_plan=layout_plan,
                 sample=sample_text(rm), broll_rule=broll_rule(),
                 editing=tpl("editing"), edit_design="（还没定，由你在这份稿子里定）")
    if meta.get("visual_req"):   # 12-11 首页理解出来的画面要求（版式、风格、录屏、转场、节奏……）
        prompt += "\n\n## 作者这次对画面的要求（优先级最高，必须照做；和上面的默认规则冲突时以这里为准）\n" + meta["visual_req"]
    sysmsg = "你是资深短视频导演，熟悉 OneDraft 的版式库。只输出 JSON。"
    job["progress"] = "AI 正在写导演稿"
    sc = ai.chat_json("director", sysmsg, prompt, on_text=lambda t: job.__setitem__("text", t), max_tokens=16000)
    sc = _merge_voice(sc, v, cid, meta)
    ed0 = sc.get("edit_design")   # 12-17 剪辑设计：返修时模型漏了就带回第一轮的
    if style and not sc.get("style_pack"): sc["style_pack"] = style
    sc["packaging_preset"] = sc.get("packaging_preset") or pk
    f = d / "script.json"
    if f.exists(): shutil.copy2(f, d / f"script.{time.strftime('%m%d-%H%M%S')}.json")
    wj(f, sc)
    out, errs, warns = run_check(f); rounds = 0
    msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": prompt}, {"role": "assistant", "content": json.dumps(sc, ensure_ascii=False)}]
    while (errs or len(warns) > 3) and rounds < 2:
        rounds += 1; job["progress"] = f"检查有 {len(errs)} 个错误、{len(warns)} 个提醒，AI 第 {rounds} 轮返修"; job["text"] = ""
        rep = "\n".join(errs + warns[:15])
        msgs2 = msgs + [{"role": "user", "content": tpl("fix", report=rep)}]
        txt = ai.chat("director", msgs2, json_mode=True, on_text=lambda t: job.__setitem__("text", t), max_tokens=16000)
        try: sc2 = ai.parse_json(txt)
        except ai.AIError: break
        sc = _merge_voice(sc2, v, cid, meta)
        if ed0 and not sc.get("edit_design"): sc["edit_design"] = ed0
        wj(f, sc)
        msgs = msgs + [{"role": "user", "content": tpl("fix", report=rep)}, {"role": "assistant", "content": json.dumps(sc, ensure_ascii=False)}]
        out, errs, warns = run_check(f)
    # 导演稿写好了：口播稿上的修改提示清掉
    mf = d / "draft.json"; m = jl(mf, {}) or {}
    if m.get("redirect"): m.pop("redirect", None); wj(mf, m)
    log(cid, {"task": "director", "rounds": rounds, "errors": errs, "warnings": warns[:20]})
    return {"errors": errs, "warnings": warns, "rounds": rounds, "check": out[-3000:]}


def save_line_visual(cid, b):
    """作者在页面上改某一句的画面（直接改 JSON 片段）。"""
    f = cdir(cid) / "script.json"; sc = jl(f)
    if not sc: raise ValueError("还没有导演稿")
    before = _types(cid)
    for l in sc.get("lines") or []:
        if l["id"] == b.get("id"):
            for k in ("visual", "aroll_fx", "camera", "transition", "sticker", "sfx", "sfx_reason", "kw_fx"):
                if k in b:
                    if b[k] in (None, "", [], {}): l.pop(k, None)
                    else: l[k] = b[k]
    wj(f, sc)
    out, errs, warns = run_check(f)
    if "kw_fx" in b: before[b.get("id")] = "broll"   # 重点词动效也同步到项目（借用素材句的同步）
    return {"ok": True, "errors": errs, "warnings": warns, "synced": sync_projects(cid, before)}


def _types(cid):
    sc = jl(cdir(cid) / "script.json") or {}
    return {l["id"]: (l.get("visual") or {}).get("type") for l in sc.get("lines") or []}


def sync_projects(cid, before):
    """12-11 导演稿页改了素材句（broll）：同步到用这份导演稿建的项目。before = {句号: 改之前的画面类型}"""
    try:
        import pipeline as P
        sc = jl(cdir(cid) / "script.json") or {}
        ids = {l["id"] for l in sc.get("lines") or [] if l["id"] in before and ((l.get("visual") or {}).get("type") == "broll" or before[l["id"]] == "broll")}
        if not ids: return 0
        n = 0
        for pid in P.projects_of_draft(f"scripts/{cid}/script.json"):
            pp = P.load(pid); n += P.sync_visuals(sc["lines"], P.pdir(pid) / pp["script"], ids)
        return n
    except Exception:
        return 0


def line_broll(cid, b):
    """导演稿页：把一句改成素材空镜（拖「空镜」到这句上）。搜索词由这句话（或作者写的画面）改写成英文。"""
    import media as MD
    f = cdir(cid) / "script.json"; sc = jl(f)
    if not sc: raise ValueError("还没有导演稿")
    l = next((x for x in sc["lines"] if x["id"] == b.get("id")), None)
    if not l: raise ValueError("找不到这句")
    before = _types(cid)
    want = (b.get("query") or "").strip() or l.get("text", "")
    q = MD.to_query(want)
    keep = {k: v for k, v in (l.get("visual") or {}).items() if k == "title"}
    l["visual"] = {"type": "broll", "query": q, "alt": [], "zh": want, **keep}
    wj(f, sc)
    out, errs, warns = run_check(f)
    return {"ok": True, "query": q, "errors": errs, "warnings": warns, "synced": sync_projects(cid, before)}


def regen_lines(job, cid, ids, instruction=""):
    """只重配某几句的画面。"""
    f = cdir(cid) / "script.json"; sc = jl(f)
    if not sc: raise ai.AIError("还没有导演稿")
    before = _types(cid)
    sel = [l for l in sc["lines"] if l["id"] in set(ids)]
    pk = sc.get("packaging_preset") or "default"; P = packaging(pk)
    rm = sc.get("record_mode") or "talking"
    other_used = [(l.get("visual") or {}).get("layout") for l in sc["lines"] if l["id"] not in set(ids) and (l.get("visual") or {}).get("layout")]
    layout_plan, picked_layouts = plan_layouts_for_director(sel, P, job=job, already_used=other_used, return_picked=True)
    user_picks = [x["title"] for x in D.get_picks(cid) if x.get("kind") == "版式"]
    only_layouts = (picked_layouts | set(ESSENTIAL_LAYOUTS) | set(user_picks)) if picked_layouts else None
    prompt = tpl("director", common=common(), voice=json.dumps({"lines": sel}, ensure_ascii=False), aspect=sc.get("aspect", ""), platform=str(sc.get("platform")),
                 packaging=f"{pk}（{P.get('name', '')}）", style_pack=sc.get("style_pack", ""), record_mode=rm, picks=picks_text(cid),
                 guide=guide_text(), layouts=layouts_text(only=only_layouts), styles=styles_text(),
                 title_presets=title_presets_text(P), huazi=huazi_text(), textanim_in=textanim_text("in"), textanim_out=textanim_text("out"),
                 sfx=sfx_text(), transitions=assets("转场"), fx=fx_for_director(P, rm), layout_plan=layout_plan,
                 sample="（略）", broll_rule=broll_rule(),
                 editing=tpl("editing"), edit_design=json.dumps(sc.get("edit_design") or {}, ensure_ascii=False))
    prompt += f"\n\n这次只给上面这几句重新配画面（全片其它句已经用了这些版式：{', '.join(sorted(set(other_used)))}，尽量换别的）。{('作者的要求：' + instruction) if instruction else ''}\nedit_design 不用输出、不要改；这几句里有 key_line 或 plain_lines 的照它办（重点句最强、留素句保持素）。\n只输出 JSON：{{\"lines\": [这几句]}}"
    job["progress"] = "AI 正在重配画面"
    r = ai.chat_json("director", "你是资深短视频导演，只输出 JSON。", prompt, on_text=lambda t: job.__setitem__("text", t))
    by = {l["id"]: l for l in r.get("lines") or []}
    for l in sc["lines"]:
        n = by.get(l["id"])
        if n:
            for k in ("visual", "aroll_fx", "camera", "transition", "sticker", "sfx", "sfx_reason", "kw_fx"):
                if k in n: l[k] = n[k]
            if isinstance(l.get("kw_fx"), dict):
                clean_kw = {w: fx for w, fx in l["kw_fx"].items()
                            if isinstance(w, str) and w and w in l["text"] and isinstance(fx, dict)
                            and any(fx.get(k) for k in ("huazi", "anim_in", "anim_loop", "anim_out"))}
                if clean_kw:
                    l["kw_fx"] = clean_kw
                    l["keywords"] = list(dict.fromkeys((l.get("keywords") or []) + list(clean_kw.keys())))
                else:
                    l.pop("kw_fx", None)
            if isinstance(l.get("sfx"), str):
                s = l["sfx"].strip()
                l["sfx"] = [x.strip() for x in re.split(r"[、,，]+", s) if x.strip()] if s else []
                if not l["sfx"]: l.pop("sfx", None)
            if rm == "tts": l.pop("aroll_fx", None); l.pop("camera", None)
    wj(f, sc)
    out, errs, warns = run_check(f)
    return {"errors": errs, "warnings": warns, "synced": sync_projects(cid, before)}


def preview(cid):
    """逐句画面一览（给页面画表格用）。"""
    sc = jl(cdir(cid) / "script.json")
    if not sc: return None
    out = []
    for l in sc.get("lines") or []:
        v = l.get("visual") or {}
        out.append({"id": l["id"], "role": l.get("role"), "text": l.get("text"), "chapter": l.get("chapter"), "type": v.get("type"), "layout": v.get("layout"),
                    "data": v.get("data"), "title": (v.get("title") or {}).get("text") if isinstance(v.get("title"), dict) else None, "need": v.get("need"), "query": v.get("query"), "marks": l.get("marks") or [], "keywords": l.get("keywords") or [], "kw_fx": l.get("kw_fx") or {},
                    "aroll_fx": l.get("aroll_fx"), "camera": l.get("camera"), "transition": l.get("transition"), "sticker": l.get("sticker"), "sfx": l.get("sfx"), "style": v.get("style")})
    return {"lines": out, "packaging": sc.get("packaging_preset"), "style": sc.get("style_pack"), "chapters": sc.get("chapters") or []}


# ---------------- 发布文案 ----------------
def gen_publish(job, cid):
    d = cdir(cid); sc = jl(d / "script.json") or get_voice(cid)
    if not sc: raise ai.AIError("先写好口播稿")
    plat = sc.get("platform") or ["小红书", "抖音", "B站"]
    brief = {k: sc.get(k) for k in ("topic", "title_options", "chapters", "cover", "facts_checked")}
    brief["lines"] = [{"id": l["id"], "role": l.get("role"), "text": l.get("text")} for l in sc.get("lines") or []]
    prompt = tpl("publish", common=common(), script=json.dumps(brief, ensure_ascii=False), platform="、".join(plat) if isinstance(plat, list) else str(plat))
    prompt += RECENT_NOTE + recent_titles_text(cid)   # 12-17 标题去重：带上最近几篇的标题
    job["progress"] = "AI 正在写发布文案"
    txt = ai.chat("publish", [{"role": "system", "content": "你是小红书 / 抖音 / B站运营，按要求的 Markdown 格式输出，不要多余解释。"}, {"role": "user", "content": prompt}],
                  on_text=lambda t: job.__setitem__("text", t))
    txt = re.sub(r"^```(?:markdown|md)?\s*\n", "", txt.strip()); txt = re.sub(r"\n```\s*$", "", txt) if txt.count("```") % 2 else txt
    f = d / "发布文案.md"
    if f.exists(): shutil.copy2(f, d / f"发布文案.{time.strftime('%m%d-%H%M%S')}.md")
    f.write_text(txt.strip() + "\n", encoding="utf-8")
    parsed = D.parse_publish(txt)
    log(cid, {"task": "publish", "blocks": len(parsed)})
    if not parsed: raise ai.AIError("发布文案格式不对，工作台读不出来：点「重新生成」再试")
    return {"platforms": len(parsed)}


# ---------------- 封面 ----------------
COVERS = OP.CONF_DIR / "covers"   # 封面任务的提示词和出图目录（应用版：配置目录，不是程序目录）


def gen_cover(job, cid):
    """12-15 拆成两段：本任务只写提示词，AI 队列马上空出来；收图在 slow 队列的 collect_covers 里慢慢等。"""
    d = cdir(cid); sc = jl(d / "script.json") or get_voice(cid)
    if not sc: raise ai.AIError("先写好口播稿")
    asp = sc.get("aspect") or "9x16"; plats = sc.get("platform") or []
    sizes = "竖版 1024x1536" + ("、横版 1536x1024" if asp == "16x9" or "B站" in json.dumps(plats, ensure_ascii=False) else "")
    prompt = tpl("cover", topic=sc.get("topic") or cid, cover=json.dumps(sc.get("cover") or {}, ensure_ascii=False), packaging=sc.get("packaging_preset") or "", sizes=sizes)
    job["progress"] = "AI 正在写封面提示词"
    r = ai.chat_json("cover", "你是封面设计师，只输出 JSON。", prompt, on_text=lambda t: job.__setitem__("text", t))
    items = [x for x in r.get("items") or [] if x.get("prompt")]
    if not items: raise ai.AIError("没写出封面提示词")
    (COVERS / "jobs").mkdir(parents=True, exist_ok=True)
    n = 1
    while (COVERS / "jobs" / f"{cid}_cover_r{n}.json").exists(): n += 1
    name = f"{cid}_cover_r{n}"
    wj(COVERS / "jobs" / f"{name}.json", {"model": "gpt-image-2.5", "items": items})
    log(cid, {"task": "cover", "job": name, "items": len(items)})
    import jobs as J
    J.submit("cover", cid, collect_covers, cid, name, len(items), lane="slow")
    return {"queued": name, "items": len(items)}


def collect_covers(job, cid, name, n):
    """生图 watcher 出一张收一张（slow 队列，最长 10 分钟，旧版只等 4 分钟还占着 AI 队列）；没收齐的交给后台线程继续补。"""
    d = cdir(cid); out = COVERS / "out" / name
    deadline = time.time() + 600
    while time.time() < deadline:
        got = sorted(out.glob("*.png")) if out.exists() else []
        if len(got) >= n: break
        job["progress"] = (f"已出 {len(got)}/{n} 张图，等生图队列" if got else "已放进生图队列，等出图") + "（最长 10 分钟）"
        time.sleep(5)
    got = sorted(out.glob("*.png")) if out.exists() else []
    if not got: raise ai.AIError(f"提示词已放进生图队列（{name}），10 分钟没出图：看看 {COVERS}/out/_watcher.log，或双击 covers/生成封面.command")
    (d / "cover").mkdir(exist_ok=True)
    for p in got:
        t = d / "cover" / f"r{n}_{p.name}"
        if not t.exists(): shutil.copy2(p, t)
    log(cid, {"task": "cover", "job": name, "images": len(got), "wanted": n})
    if len(got) < n:
        job["warn"] = f"封面先收到 {len(got)}/{n} 张；剩下生成出来会自动补进草稿"
        threading.Thread(target=_late_covers, args=(cid, name, n), daemon=True).start()
    return {"job": name, "images": len(got), "wanted": n}


def _late_covers(cid, name, n):
    """迟到的封面：出来就补进草稿（后台线程，不占任务队列），最多再等 15 分钟。"""
    out = COVERS / "out" / name; d = cdir(cid); deadline = time.time() + 900
    while time.time() < deadline:
        time.sleep(30)
        try:
            got = sorted(out.glob("*.png")) if out.exists() else []
            fresh = [p for p in got if not (d / "cover" / f"r{n}_{p.name}").exists()]
            if fresh:
                for p in fresh: shutil.copy2(p, d / "cover" / f"r{n}_{p.name}")
                log(cid, {"task": "cover", "job": name, "images": len(got), "wanted": n, "late": True})
            if len(got) >= n: return
        except Exception: pass


# ---------------- 学偏好 ----------------
def learn(job, cid=None):
    pend = D.feedback_pending(cid)
    if not pend: return {"rules": 0, "summary": "没有待学习的修改"}
    edits = "\n".join(f"- [{e.get('platform')} · {e.get('field')}] {e.get('before', '')[:300]} → {e.get('after', '')[:300]}" for e in pend[:80])
    job["progress"] = "AI 正在总结你的修改"
    r = ai.chat_json("learn", "你是文案编辑，只输出 JSON。", tpl("learn", edits=edits, prefs=prefs()), on_text=lambda t: job.__setitem__("text", t))
    rules = r.get("rules") or []
    if rules:
        f = SCRIPTS / "修改记录.md"
        t = f.read_text(encoding="utf-8") if f.exists() else "# 修改记录\n\n| 日期 | 稿子 | 作者改了什么 | 以后怎么做 |\n|---|---|---|---|\n"
        topic = pend[0].get("topic", "") if cid else "多篇"
        add = "".join(f"| {time.strftime('%Y-%m-%d')} | {topic}（{x.get('scope', '')}） | {str(x.get('what', '')).replace('|', '／')} | {str(x.get('rule', '')).replace('|', '／')} |\n" for x in rules)
        f.write_text(t.rstrip("\n") + "\n" + add, encoding="utf-8")
    # 标记已学
    lines = D.FEED.read_text(encoding="utf-8").splitlines(); out = []
    for ln in lines:
        try:
            e = json.loads(ln)
            if not e.get("done") and (cid is None or e.get("card") == cid): e["done"] = True
            out.append(json.dumps(e, ensure_ascii=False))
        except Exception: out.append(ln)
    D.FEED.write_text("\n".join(out) + "\n", encoding="utf-8")
    return {"rules": len(rules), "summary": r.get("summary", "")}


def voice_from_script(cid):
    """以前在 Claude 对话里写好的稿子没有 voice.json：从导演稿还原一份口播稿（算已确认），这样也能在工作台里接着改。"""
    sc = jl(cdir(cid) / "script.json")
    if not sc or not sc.get("lines"): return None
    v = {k: sc.get(k) for k in ("topic", "topic_type", "title_options", "opening", "cover", "structure", "opening_pattern", "packaging_preset", "record_mode",
                                 "target_duration", "chapters", "library_used", "materials_needed", "mode", "platform", "aspect")}
    v["lines"] = [{k: l.get(k) for k in ("id", "role", "text", "chapter", "keywords", "emotion") if l.get(k) is not None} for l in sc["lines"]]
    v.update(generated_at="从已有导演稿还原", confirmed_at=time.strftime("%Y-%m-%d %H:%M"), notes="这篇是以前在 Claude 对话里写的，口播稿从导演稿还原。")
    wj(voice_path(cid), v)
    return v


def state(cid):
    """草稿详情页要的全部东西。"""
    d = cdir(cid)
    if not (d / "voice.json").exists(): voice_from_script(cid)
    pv = preview(cid)
    v = get_voice(cid)
    if v and (v.get("title_options") or []) and not v.get("title_check"):   # 12-17：自检上线前写的稿子还没有自检结果：打开时现查一遍给页面看（程序查，不调模型、不写文件）
        v["title_check"] = check_titles(cid, v, v.get("mode") or "rebuild")
    return {"voice": v, "director": pv, "has_publish": (d / "发布文案.md").exists(), "log": (jl(d / "ai_log.json", []) or [])[-10:],
            "picks": D.get_picks(cid), "meta": jl(d / "draft.json", {}) or {}}
