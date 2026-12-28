"""草稿页：每个 scripts/<文件夹> 是一张卡片——选题 → 创作中 → 待发布 → 已发布。

一个文件夹里可能有：
  draft.json      卡片自己的信息：stage（手动指定的阶段）、topic / note（选题时写的）、platform、aspect、links（各平台发布链接）
  script.json     导演稿（文案 Skill 写）；script_*.json 是其他版本
  提词稿.md        口播稿（check_script 生成）
  发布文案.md      各平台标题 / 正文 / 话题 / 置顶评论（文案 Skill 写）
  cover*.png|jpg|webp 或 cover/ 文件夹   封面（封面 Skill 写）
视频：projects/ 里用了同一份导演稿（id 相同）的项目，自动带出预览视频、剪映草稿名、终版视频。
"""
import json, re, sys, time
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

ROOT = OP.CODE_ROOT
SCRIPTS = OP.SCRIPTS
PROJECTS = OP.PROJECTS
STAGES = ["选题", "创作中", "待发布", "已发布"]
PLATS = ["小红书", "抖音", "B站", "视频号", "快手", "YouTube"]
IMG = {".png", ".jpg", ".jpeg", ".webp"}


def jl(p, d=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return d


def url(p):
    return "/files/" + OP.rel(Path(p).resolve()) + f"?v={int(Path(p).stat().st_mtime)}"


def plat_of(name):
    for p in PLATS:
        if p.lower() in name.lower() or (p == "B站" and re.search(r"b\s*站|bilibili|哔哩", name, re.I)):
            return p
    return None


def parse_publish(md):
    """发布文案.md → [{name, platform, fields:[{k, v}]}]。
    ## 段落名（平台）；### 字段名，或 **字段名** 单独一行；字段内容优先取代码块，否则取普通文字。"""
    secs, cur, fld, buf, code, incode = [], None, None, [], [], False

    def flush():
        nonlocal buf, code
        if cur is not None and (buf or code or fld):
            v = "\n".join(code).strip() if code else "\n".join(buf).strip()
            if v or fld:
                cur["fields"].append({"k": fld or "内容", "v": v})
        buf, code = [], []

    for ln in md.splitlines():
        if ln.strip().startswith("```"):
            if incode:
                incode = False
            else:
                incode = True
                if code: code.append("")
            continue
        if incode:
            code.append(ln); continue
        m2 = re.match(r"^##\s+(.+?)\s*$", ln)
        m3 = re.match(r"^###\s+(.+?)\s*$", ln) or re.match(r"^\s*[-*]?\s*\*\*(.+?)\*\*\s*[：:]?\s*$", ln)
        if m2 and not ln.startswith("###"):
            flush(); fld = None
            cur = {"name": m2.group(1), "platform": plat_of(m2.group(1)), "fields": []}; secs.append(cur)
        elif m3 and cur is not None:
            flush(); fld = m3.group(1).strip("：: ")
        elif cur is not None:
            m4 = re.match(r"^\s*[-*]?\s*\*\*(.+?)\*\*\s*[：:]\s*(.+)$", ln)   # **标题**：一行内容
            if m4:
                flush(); cur["fields"].append({"k": m4.group(1), "v": m4.group(2).strip()}); fld = None
            elif ln.strip() and not ln.startswith("# "):
                buf.append(ln)
    flush()
    return [s for s in secs if s["fields"]]


def _projects_by_script():
    out = {}
    if not PROJECTS.exists(): return out
    for d in sorted(PROJECTS.iterdir()):
        p = jl(d / "project.json")
        if not p or p.get("archived") and p.get("test"): continue
        sc = jl(d / p["script"]) if p.get("script") else None
        if not sc or not sc.get("id"): continue
        st = jl(d / "status.json", {}) or {}
        stg = st.get("stages", {})
        W = d / "work"
        fin = next((f for f in sorted(d.glob("*.mp4")) if "终版" in f.name or "final" in f.name.lower()), None)
        out.setdefault(sc["id"], []).append({
            "id": d.name, "title": p.get("title"), "aspect": p.get("aspect"), "test": bool(p.get("test")),
            "pushed": (stg.get("push") or {}).get("state") == "done", "draft": st.get("draft"),
            "preview": url(W / "preview.mp4") if (W / "preview.mp4").exists() else None,
            "final": url(fin) if fin else None,
            "publish_md": d / "发布文案.md" if (d / "发布文案.md").exists() else None})
    return out


def _auto_stage(c):
    if any((c["links"] or {}).values()): return "已发布"
    if not c["has_script"]: return "选题"
    real = [p for p in c["projects"] if not p["test"]]
    if any(p["pushed"] or p["final"] for p in real) and c["covers"] and c["publish"]: return "待发布"
    return "创作中"


def list_drafts():
    SCRIPTS.mkdir(exist_ok=True)
    byscript = _projects_by_script()
    cards = []
    for d in sorted(SCRIPTS.iterdir()):
        if not d.is_dir() or d.name.startswith(("_", ".")): continue
        meta = jl(d / "draft.json", {}) or {}
        sc = jl(d / "script.json")
        if not sc and not meta: continue
        sc = sc or {}
        projs = [{k: v for k, v in p.items() if k != "publish_md"} for p in byscript.get(sc.get("id"), [])] if sc.get("id") else []
        pub_md = next((p["publish_md"] for p in byscript.get(sc.get("id"), []) if p["publish_md"] and not p["test"]), None) if sc.get("id") else None
        pub_md = pub_md or (d / "发布文案.md" if (d / "发布文案.md").exists() else None)
        covers = sorted([f for f in d.glob("cover*") if f.suffix.lower() in IMG] +
                        ([f for f in (d / "cover").iterdir() if f.suffix.lower() in IMG] if (d / "cover").is_dir() else []),
                        key=lambda f: f.stat().st_mtime, reverse=True)
        plat = meta.get("platform") or sc.get("platform") or []
        if isinstance(plat, str): plat = [p for p in PLATS if plat_of(plat) and (p.lower() in plat.lower() or (p == "B站" and re.search(r"b\s*站|bilibili|哔哩", plat, re.I)))] or [plat]
        mt = max([f.stat().st_mtime for f in d.iterdir() if f.is_file()] or [d.stat().st_mtime])
        c = {"id": d.name, "dir": f"scripts/{d.name}",
             "topic": sc.get("topic") or meta.get("topic") or d.name, "note": meta.get("note", ""),
             "titles": [t.get("text") or t.get("title") or "" if isinstance(t, dict) else str(t) for t in (sc.get("title_options") or [])], "cover_plan": sc.get("cover") or {},
             "aspect": sc.get("aspect") or meta.get("aspect") or "", "platform": plat,
             "duration": sc.get("target_duration"), "packaging": sc.get("packaging_preset"), "mode": sc.get("mode"),
             "topic_type": sc.get("topic_type"), "chapters": sc.get("chapters") or [], "n_lines": len(sc.get("lines") or []),
             "has_script": bool(sc.get("lines")),
             "script": url(d / "script.json") if (d / "script.json").exists() else None,
             "variants": [{"name": f.stem.replace("script_", ""), "url": url(f)} for f in sorted(d.glob("script_*.json"))],
             "prompter": url(d / "提词稿.md") if (d / "提词稿.md").exists() else None,
             "publish_url": url(pub_md) if pub_md else None,
             "publish": parse_publish(pub_md.read_text(encoding="utf-8")) if pub_md else [],
             "covers": [url(f) for f in covers], "projects": projs,
             "links": meta.get("links") or {}, "stage_manual": meta.get("stage"), "claimed": meta.get("claimed"), "archived": bool(meta.get("archived")), "redirect": meta.get("redirect"), "pub_edits": len(feedback_pending(d.name)), "picks": (jl(d / "picks.json", {}) or {}).get("items", []), "voice_state": (lambda v: "" if not v else "confirmed" if v.get("confirmed_at") else "draft")(jl(d / "voice.json")), "script_at": time.strftime("%Y-%m-%d %H:%M", time.localtime((d / "script.json").stat().st_mtime)) if (d / "script.json").exists() else "", "archived_at": meta.get("archived_at"), "intent": meta.get("intent"), "prompt": meta.get("prompt") or claim_prompt(d.name, meta), "refs": [{k: r.get(k) for k in ("id", "title", "url", "author", "likes", "note_type")} for r in (meta.get("refs") or [])], "updated": mt}
        c["stage_auto"] = _auto_stage(c)
        c["stage"] = c["stage_manual"] if c["stage_manual"] in STAGES else c["stage_auto"]
        cards.append(c)
    cards.sort(key=lambda c: -c["updated"])
    return {"stages": STAGES, "platforms": PLATS, "cards": cards}


FEED = SCRIPTS / "发布文案修改记录.jsonl"


def feedback_pending(cid=None):
    out = []
    if FEED.exists():
        for ln in FEED.read_text(encoding="utf-8").splitlines():
            try: e = json.loads(ln)
            except Exception: continue
            if not e.get("done") and (cid is None or e.get("card") == cid): out.append(e)
    return out


def _field_span(lines, sec, field):
    """在 发布文案.md 里找「## sec」下「### field」的内容行范围 [a, b)（代码块内部，或标题后的普通文字）。"""
    i = next((k for k, l in enumerate(lines) if re.match(r"^##\s+" + re.escape(sec) + r"\s*$", l)), None)
    if i is None: return None
    end = next((k for k in range(i + 1, len(lines)) if re.match(r"^##\s", lines[k]) and not lines[k].startswith("###")), len(lines))
    pat = re.compile(r"^(###\s+" + re.escape(field) + r"\s*$|\s*[-*]?\s*\*\*" + re.escape(field) + r"\*\*\s*[：:]?\s*$)")
    j = next((k for k in range(i + 1, end) if pat.match(lines[k])), None)
    if j is None: return None
    nxt = next((k for k in range(j + 1, end) if re.match(r"^###\s", lines[k]) or re.match(r"^\s*[-*]?\s*\*\*.+\*\*\s*[：:]?\s*$", lines[k])), end)
    f1 = next((k for k in range(j + 1, nxt) if lines[k].strip().startswith("```")), None)
    if f1 is not None:
        f2 = next((k for k in range(f1 + 1, nxt) if lines[k].strip().startswith("```")), None)
        if f2 is not None: return (f1 + 1, f2)
    a = j + 1
    while a < nxt and not lines[a].strip(): a += 1
    b = nxt
    while b > a and not lines[b - 1].strip(): b -= 1
    return (a, b)


def save_publish(cid, b):
    """改发布文案的一个字段：写回 发布文案.md（项目里那份和文稿文件夹那份都改），第一次改前备份 AI 原稿，并记进修改记录给文案 Skill 学。"""
    d = SCRIPTS / cid; _meta_path(cid)
    sec, field, new, old = b.get("section"), b.get("field"), (b.get("value") or "").rstrip(), (b.get("old") or "").rstrip()
    if not sec or not field: raise ValueError("缺少平台或字段")
    sc = jl(d / "script.json", {}) or {}
    files = [d / "发布文案.md"] + [p["publish_md"] for p in _projects_by_script().get(sc.get("id"), []) if p.get("publish_md")]
    done = 0
    for f in files:
        if not f or not Path(f).exists(): continue
        f = Path(f); lines = f.read_text(encoding="utf-8").split("\n")
        sp = _field_span(lines, sec, field)
        if not sp: continue
        cur = "\n".join(lines[sp[0]:sp[1]]).rstrip()
        if cur != old and old: continue        # 这份文件的这块不是页面上看到的那版（比如项目里的 B站简介填了章节时间），不动
        bak = f.with_name("发布文案.原稿.md")
        if not bak.exists(): bak.write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
        lines[sp[0]:sp[1]] = new.split("\n")
        f.write_text("\n".join(lines), encoding="utf-8"); done += 1
    if not done: raise ValueError("没找到这一块，可能文件刚被改过：刷新页面再试")
    if new != old:
        with FEED.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M"), "card": cid, "topic": sc.get("topic") or cid, "platform": sec, "field": field,
                                 "before": old, "after": new, "done": False}, ensure_ascii=False) + "\n")
    return {"ok": True, "pending": len(feedback_pending(cid))}


def save_lines(cid, b):
    """改口播稿：只改导演稿 script.json 里各句的 text，重新生成 提词稿.md，改动记进修改记录给文案 Skill 学。"""
    import subprocess, sys
    d = SCRIPTS / cid; _meta_path(cid)
    f = d / "script.json"
    sc = jl(f)
    if not sc: raise ValueError("这张卡片还没有导演稿")
    bak = d / "script.原稿.json"
    if not bak.exists(): bak.write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    by = {l.get("id"): l for l in sc.get("lines") or []}
    changed, skipped = [], []
    for ch in b.get("changes") or []:
        l = by.get(ch.get("id")); new = (ch.get("after") or "").strip()
        if not l or not new: continue
        if (l.get("text") or "") != (ch.get("before") or ""): skipped.append(ch["id"]); continue
        if l.get("text") == new: continue
        l["text"] = new; changed.append({"id": ch["id"], "before": ch.get("before") or "", "after": new, "role": l.get("role")})
    if not changed:
        return {"ok": True, "changed": 0, "skipped": skipped, "check": ""}
    f.write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "motion/tools/check_script.py"), str(f), "--prompter"], cwd=str(ROOT), capture_output=True, text=True, timeout=120)
    out = (r.stdout + r.stderr).strip()
    with FEED.open("a", encoding="utf-8") as fh:
        for c in changed:
            fh.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M"), "card": cid, "topic": sc.get("topic") or cid, "platform": "口播稿",
                                 "field": f"{c['id']}（{c['role'] or ''}）", "before": c["before"], "after": c["after"], "done": False}, ensure_ascii=False) + "\n")
    mf = d / "draft.json"; meta = jl(mf, {}) or {}
    rd = meta.get("redirect") or {"lines": []}
    rd["lines"] = sorted(set(rd["lines"]) | {c["id"] for c in changed}, key=lambda x: int(re.sub(r"\D", "", x) or 0)); rd["at"] = time.strftime("%Y-%m-%d %H:%M")
    meta["redirect"] = rd; mf.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    errs = [ln for ln in out.splitlines() if ln.startswith("✗")]
    return {"ok": True, "changed": len(changed), "skipped": skipped, "errors": errs,
            "prompter_ok": not errs, "summary": next((ln for ln in out.splitlines() if ln.startswith("共 ")), ""), "pending": len(feedback_pending(cid))}


def _meta_path(cid):
    if not re.match(r"^[\w\-一-鿿·]+$", cid): raise ValueError("卡片编号不对")
    d = SCRIPTS / cid
    if not d.is_dir(): raise ValueError("没有这张卡片")
    return d / "draft.json"


def save_meta(cid, b):
    """改阶段 / 发布链接 / 选题备注。只改传进来的键。"""
    f = _meta_path(cid); m = jl(f, {}) or {}
    if "stage" in b:
        if b["stage"] not in STAGES + [None, ""]: raise ValueError("阶段不对")
        if b["stage"]: m["stage"] = b["stage"]
        else: m.pop("stage", None)
    if "links" in b:
        m["links"] = {k: v.strip() for k, v in (b["links"] or {}).items() if isinstance(v, str) and v.strip()}
        for k in m["links"]:
            m.setdefault("published_at", {}).setdefault(k, time.strftime("%Y-%m-%d %H:%M"))
    if b.get("published_at") and b.get("platform_pub"):
        m.setdefault("published_at", {})[b["platform_pub"]] = b["published_at"]
    if "archived" in b:
        if b["archived"]: m["archived"] = True; m["archived_at"] = time.strftime("%Y-%m-%d %H:%M")
        else: m.pop("archived", None); m.pop("archived_at", None)
    for k in ("topic", "note", "platform", "aspect", "claimed"):
        if k in b: m[k] = b[k]
    f.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True}


def _unique_cid(base):
    cid, n = base, 2
    while (SCRIPTS / cid).exists():
        cid = f"{base}_{n}"; n += 1
    return cid


def new_topic(b):
    t = (b.get("topic") or "").strip()
    if not t: raise ValueError("选题不能为空")
    short = re.sub(r"[^\w一-鿿]+", "", t)[:12] or "选题"
    cid = _unique_cid(f"t{time.strftime('%m%d%H%M')}_{short}")
    d = SCRIPTS / cid; d.mkdir(parents=True, exist_ok=False)
    m = {"topic": t, "note": (b.get("note") or "").strip(), "platform": b.get("platform") or [],
         "aspect": b.get("aspect") or "9x16", "created": time.strftime("%Y-%m-%d %H:%M")}
    (d / "draft.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"id": cid}


# ---------------- 对标库 → 选题（12-08） ----------------
BD_INTENT = {"topic": "参考这条对标，写我们自己的选题", "replicate": "照这条对标的结构复刻", "derive": "二创这条对标"}


def from_breakdown(bid, b):
    """对标库卡片一键转选题：在 scripts/ 新建卡片，refs 里带上这条对标（标题、数据、链接、拆解编号、正文 / 转写前 3000 字）。"""
    intent = b.get("intent", "topic")
    if intent not in BD_INTENT: raise ValueError("不认识的用法")
    d0 = (OP.BREAKDOWN / bid).resolve()
    if d0.parent != OP.BREAKDOWN.resolve() or not (d0 / "breakdown.json").exists(): raise ValueError("找不到这条对标")
    bd = jl(d0 / "breakdown.json", {}); m = jl(d0 / "meta.json", {}); src = bd.get("source") or {}
    text = bd.get("parsed_text") or (jl(d0 / "stats.json", {}) or {}).get("full_text") or ""
    title = m.get("title_original") or (bd.get("title") or {}).get("text") or m.get("title") or bid
    ref = {"id": m.get("sail_id") or bid, "title": title, "url": src.get("url") or m.get("url", ""), "author": src.get("creator") or m.get("creator", ""),
           "note_type": "video", "likes": src.get("likes") or m.get("likes", ""), "breakdown_id": bid, "content": text[:3000], "full": bool(text)}
    t = (b.get("topic") or "").strip() or title
    short = re.sub(r"[^\w一-鿿]+", "", t)[:12] or "选题"
    cid = _unique_cid(f"t{time.strftime('%m%d%H%M%S')}_{short}")
    d = SCRIPTS / cid; d.mkdir(parents=True, exist_ok=False)
    note = (b.get("note") or "").strip()
    meta = {"topic": t, "note": BD_INTENT[intent] + ("。" + note if note else ""), "platform": b.get("platform") or ["小红书", "抖音", "B站"],
            "aspect": b.get("aspect") or "9x16", "created": time.strftime("%Y-%m-%d %H:%M"), "source": "breakdown", "intent": intent, "refs": [ref]}
    (d / "draft.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    full = bd.get("kind") != "imported"
    if intent == "replicate":
        prompt = f"领选题 {cid}：照对标 {bid}（breakdown/{bid}/breakdown.json）复刻成我的视频文案。" + ("" if full else "这条只有标题、数据和解析文本，没拆结构，先从解析文本里理出结构再写。")
    elif intent == "derive":
        prompt = f"领选题 {cid}：二创对标 {bid}（breakdown/{bid}/），改成我的视频文案。"
    else:
        prompt = f"领选题 {cid}：卡片里附了对标 {bid}（draft.json 的 refs，档案在 breakdown/{bid}/），参考它的切入点写我们自己的稿子。"
    meta["prompt"] = prompt; (d / "draft.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"id": cid, "prompt": prompt}


def claim_prompt(cid, meta):
    """选题卡片上「复制指令」用的话：卡片里没存 prompt 时（手动新建、旧卡片）按 refs / 用法现编一句。"""
    refs = meta.get("refs") or []; it = meta.get("intent")
    if refs:
        r = refs[0]; bid = r.get("breakdown_id")
        if it == "replicate":
            return f"领选题 {cid}：照对标 {bid}（breakdown/{bid}/breakdown.json）复刻成我的视频文案。" + ("这条只有标题、数据和解析文本，没拆结构，先从解析文本里理出结构再写。" if str(bid).startswith("sail-") else "") if bid else f"领选题 {cid}：复刻卡片里的参考笔记（draft.json 的 refs），先拆解再按它写我的视频文案。"
        if it == "derive":
            return f"领选题 {cid}：二创卡片里的参考（draft.json 的 refs）" + (f"，对标档案在 breakdown/{bid}/" if bid else "") + "，改成我的视频文案。"
        return f"领选题 {cid}：卡片里附了参考（draft.json 的 refs" + (f"，对标档案在 breakdown/{bid}/" if bid else "") + "），参考它的切入点写我们自己的稿子。"
    return f"领选题 {cid}：按卡片里的选题和说明写一篇视频文案。"


# ---------------- 12-10 素材库「添加至草稿」：选的转场 / 人物特效等，导演稿必须用上 ----------------
PICK_KINDS = ["版式", "风格包", "转场", "人物特效", "画面特效", "视频动画", "文字动画", "花字", "贴纸", "滤镜", "气泡", "字幕模板", "文字模板", "版式"]


def picks_path(cid):
    return _meta_path(cid).parent / "picks.json"


def get_picks(cid):
    return (jl(picks_path(cid), {}) or {}).get("items", [])


def add_picks(cid, b):
    items = get_picks(cid); have = {(x["kind"], str(x["id"])) for x in items}; n = 0
    for x in b.get("items") or []:
        k = (x.get("kind"), str(x.get("id")))
        if not k[0] or not k[1] or k in have: continue
        items.append({"kind": x["kind"], "id": str(x["id"]), "title": x.get("title", ""), **({"label": x["label"]} if x.get("label") else {}), "vip": bool(x.get("vip")), "added_at": time.strftime("%Y-%m-%d %H:%M")})
        have.add(k); n += 1
    picks_path(cid).write_text(json.dumps({"items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True, "added": n, "items": items}


def remove_pick(cid, b):
    items = [x for x in get_picks(cid) if not (x["kind"] == b.get("kind") and str(x["id"]) == str(b.get("id")))]
    picks_path(cid).write_text(json.dumps({"items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True, "items": items}


def downloaded_assets(kind):
    """导演扩展挑素材用：剪映里已下载（本机有资源）的某类素材名字，会员的标出来。"""
    cat = jl(OP.catalog_path("jianying_assets.json"), {}) or {}   # 应用版：这台机器扫出来的那份优先，没有就用包里带的
    return [{"title": x.get("title"), "id": x.get("id"), "vip": bool(x.get("vip"))} for x in cat.get(kind, []) if isinstance(x, dict) and x.get("res")]


if __name__ == "__main__":
    import sys as _s
    a = _s.argv[1:]
    if a[:1] == ["picks"] and len(a) > 1:
        print(json.dumps(get_picks(a[1]), ensure_ascii=False, indent=1))
    elif a[:1] == ["assets"] and len(a) > 1:
        xs = downloaded_assets(a[1]); free = [x["title"] for x in xs if not x["vip"]]; vip = [x["title"] for x in xs if x["vip"]]
        print(f"「{a[1]}」已下载 {len(xs)} 个。免费：" + "、".join(free) + ("\n会员：" + "、".join(vip) if vip else ""))
    else:
        print("用法：python3 workbench/drafts.py picks <草稿id>   |   python3 workbench/drafts.py assets <转场|人物特效|画面特效|…>")
