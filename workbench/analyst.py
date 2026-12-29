"""OneDraft · 对标库的 AI 能力（12-10）：贴链接入库、下载视频、AI 拆解报告、对标检测、深度拆解（看图）、复盘结论。

- 下载和快速拆解在 wbpipe/（小红书免登录下载、抖音、B站带字幕、硬指标、9 章节报告）。
- 模型调用统一走 ai.py（DeepSeek 写报告 / 检测，GLM 看图做深度拆解）。
- 对标条目仍然是 breakdown/<编号>/ 一条一个文件夹：贴链接进来的叫 lk-<平台>-<帖子号>，深度拆解完新开 dbsN 并把原条目并进去。
"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

import ai
import od_paths as OP
import persona as PN

ROOT = OP.CODE_ROOT
BD = OP.BREAKDOWN
INBOX = OP.INBOX / "对标视频"
PROMPTS = Path(__file__).resolve().parent / "prompts"
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
WB_CFG = {"paths": {"videos_dir": "data/media", "reports_dir": "data/reports"}, "download": {"transcribe": False},
          "ingest": {"xhs_auto_fetch_text": True}, "ai": {"json_retries": 2}}
PLAT_CN = {"xhs": "小红书", "bilibili": "B站", "douyin": "抖音"}


def _report_now(bid):
    """给这一条当场生成 report.html（纯本地、很快）。失败不挡入库：之后点「完整报告」时服务端还会再试一次。"""
    try:
        sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_report
        breakdown_report.build(bid)
    except Exception as e:
        print(f"{bid} 报告没生成成（点「完整报告」时会再试）：", e)

CN_PLAT = {v: k for k, v in PLAT_CN.items()}


def jl(p, d=None):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d


def wj(p, o): Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


def now(): return time.strftime("%Y-%m-%d %H:%M:%S")


def tpl(name, **kw):
    t = (PROMPTS / f"{name}.md").read_text(encoding="utf-8")
    for k, v in kw.items(): t = t.replace("{{" + k + "}}", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return PN.fill(t)   # {{user}} / {{persona}} → 设置页里的称呼和人设


def _wb():
    """wbpipe 的 DeepSeek 调用换成 ai.py（统一 Key、记账、流式）。"""
    from wbpipe import process
    if not getattr(process, "_od_patched", False):
        process.call_deepseek = lambda messages, cfg: ai.chat("teardown", messages, json_mode=True, max_tokens=8000)
        process._od_patched = True
    return process


def entry(bid):
    d = (BD / bid).resolve()
    if d.parent != BD.resolve() or not (d / "breakdown.json").exists(): raise ValueError("找不到这条对标")
    return d


def _fmt(n):
    try: n = int(n or 0)
    except Exception: return str(n)
    return f"{n / 10000:.1f}万" if n >= 10000 else str(n)


def _safe(s, n=24): return re.sub(r"[^\w一-鿿]+", "", s or "")[:n]


def post_of(d):
    """把一个对标条目还原成 wbpipe 认识的 video 字典。"""
    m = jl(d / "meta.json", {}) or {}; b = jl(d / "breakdown.json", {}) or {}
    p = jl(d / "post.json") or jl(d / "monitor.json") or {}
    url = p.get("source_url") or m.get("url") or (b.get("source") or {}).get("url") or ""
    plat = p.get("platform") or CN_PLAT.get(m.get("platform") or "", "")
    if not plat: plat = "xhs" if re.search(r"xiaohongshu|xhslink|rednote", url) else "bilibili" if re.search(r"bilibili|BV[0-9A-Za-z]{10}", url) else "douyin" if "douyin" in url else ""
    nid = p.get("note_id") or ""
    if not nid:
        mm = re.search(r"(?:explore|item)/([0-9a-fA-F]{24,32})", url) or re.search(r"(BV[0-9A-Za-z]{10})", url) or re.search(r"/(?:video|note)/(\d{8,25})", url)
        nid = mm.group(1) if mm else d.name.split("-")[-1]
    vid = Path(OP.resolve(m["video"])) if m.get("video") else None
    if vid is not None and not vid.exists():   # 被整理进 _inbox/对标视频/已拆/ 之类的子文件夹了：按文件名找
        vid = next((p for p in OP.INBOX.rglob(vid.name) if p.is_file()), vid)
    sub = d / "subtitle.srt"
    return {"platform": plat, "note_id": nid, "source_url": url, "title": m.get("title") or (b.get("title") or {}).get("text") or "",
            "description": b.get("caption") or b.get("parsed_text") or "", "author_name": m.get("creator") or (b.get("source") or {}).get("creator", ""),
            "note_type": "video" if (m.get("media") or m.get("note_type") or "video") == "video" else "normal", "extra": p.get("extra") or {},
            "video_path": str(vid) if vid and vid.exists() else "", "subtitle_path": str(sub) if sub.exists() else "",
            "duration_sec": m.get("duration"), "width": m.get("width"), "height": m.get("height"),
            "cover_path": str(d / m["cover"]) if m.get("cover") and (d / m["cover"]).exists() else "", "cover_url": p.get("cover_url", "")}


# ---------------- 贴链接入库 ----------------
def ingest_link(job, text, auto=True):
    import wbsync as WBS, monitor as MON, jobs as J
    from wbpipe import ingest as WI
    job["progress"] = "解析链接"
    v = WI.ingest(text, WB_CFG)
    plat, nid = v["platform"], v["note_id"]
    by_key, by_title = WBS._existing()
    d = by_key.get(f"{plat}:{nid}"); existed = d is not None
    if not existed:
        d = BD / f"lk-{plat}-{nid}"; d.mkdir(parents=True, exist_ok=True)
        cn = PLAT_CN.get(plat, plat); title = (v.get("title") or "").strip() or "（标题待补）"
        likes = f"点赞{_fmt(v.get('likes'))} 收藏{_fmt(v.get('collects'))} 评论{_fmt(v.get('comments'))}（贴链接入库 {now()[:10]}）" if v.get("likes") is not None else ""
        desc = (v.get("description") or "").strip()
        m = {"title": title, "creator": v.get("author_name", ""), "platform": cn, "url": v.get("source_url", ""), "likes": likes,
             "published": (v.get("published_at") or "")[:10], "cover": "", "imported_from": "贴链接入库", "from_link": True,
             "media": "image" if v.get("note_type") == "normal" else "video", "note_type": v.get("note_type") or "video", "added_at": now()}
        b = {"id": d.name, "kind": "imported", "source": {"title": title, "creator": m["creator"], "platform": cn, "url": m["url"], "likes": likes, "published": m["published"],
             "note": "贴链接入库，还没拆版式 / 动效"}, "topic_type": "", "stats": {k: v.get(k) for k in ("likes", "collects", "comments", "shares")},
             "title": {"text": title, "why": ""}, "cover": {"file": "", "source": "原封面"}, "opening": {"first_3s": desc[:40], "note": "简介开头"} if desc else {},
             "caption": desc, "parsed_text": desc, "structure": [], "motion": [], "candidates": {}, "takeaways": []}
        wj(d / "meta.json", m); wj(d / "breakdown.json", b)
        try:
            cov = MON.save_cover(d, v.get("cover_url", ""), plat)
            if cov: m["cover"] = cov; wj(d / "meta.json", m)
        except Exception: pass
        for p in v.get("images") or []:   # 图文配图
            try:
                (d / "images").mkdir(exist_ok=True); shutil.copy2(Path(OP.resolve(p)), d / "images")
            except Exception: pass
        _report_now(d.name)   # 卡片一入库就把（骨架版）完整报告生成好：点「完整报告」别是 404；AI 拆解完成后会重新生成
    else:
        m = jl(d / "meta.json", {}) or {}
        if "xsec_token=" in (v.get("source_url") or "") and "xsec_token=" not in (m.get("url") or ""):   # 新链接更完整就换上
            m["url"] = v["source_url"]; wj(d / "meta.json", m)
    wj(d / "post.json", v)
    nxt = []
    # auto: "none" 只入库 / "dl" 入库+下载 / "all"（或 True）入库+下载+AI 拆解
    mode = "all" if auto is True else ("none" if not auto else str(auto))
    is_video = v.get("note_type") != "normal"
    if mode in ("dl", "all") and is_video:
        J.submit("download", d.name, download, d.name, then_teardown=(mode == "all"), lane="dl")
        nxt.append("下载 + AI 拆解已排队" if mode == "all" else "下载已排队")
    elif mode == "all":
        J.submit("teardown", d.name, teardown, d.name, lane="dl"); nxt.append("AI 拆解已排队")   # 12-15：本机转写在 dl 队列，不占 AI
    return {"id": d.name, "existed": existed, "title": (jl(d / "meta.json", {}) or {}).get("title"), "next": nxt}


# ---------------- 下载 ----------------
def _link(src, dst):
    if dst.exists(): return
    try: os.link(src, dst)
    except Exception: shutil.copy2(src, dst)


def download(job, bid, then_teardown=False):
    process = _wb()
    d = entry(bid); m = jl(d / "meta.json", {}) or {}
    if post_of(d)["video_path"]:
        job["progress"] = "已经有视频了"
    else:
        v = post_of(d)
        fn = process.DOWNLOADERS.get(v["platform"])
        if not fn: raise ValueError(f"这个平台（{v['platform'] or '未知'}）还不能下载")
        if not v["source_url"]: raise ValueError("这条没有链接")
        job["progress"] = f"正在下载（{PLAT_CN.get(v['platform'], v['platform'])}）"
        info = fn(v, WB_CFG, OP.DATA_ROOT)   # 下载和报告都写到数据目录的 data/ 下（.app 里程序目录只读）
        vp = Path(info["video_path"])
        INBOX.mkdir(parents=True, exist_ok=True)
        tag = "bili" if v["platform"] == "bilibili" else v["platform"]
        out = INBOX / f"{time.strftime('%Y-%m-%d')}-{tag}-{v['note_id']}-{_safe(info.get('title') or v['title'])}{vp.suffix or '.mp4'}"
        _link(vp, out)
        m = jl(d / "meta.json", {}) or {}
        m["video"] = f"_inbox/对标视频/{out.name}"; m["media"] = "video"; m["note_type"] = "video"
        for k_, x in (("duration", info.get("duration_sec")), ("width", info.get("width")), ("height", info.get("height"))):
            if x: m[k_] = x
        if info.get("title") and (not m.get("title") or m["title"] in ("（标题待补）", "（无标题）")): m["title"] = info["title"]
        cp = Path(info.get("cover_path") or "")
        if cp.is_file() and not (m.get("cover") and (d / m["cover"]).exists()):
            shutil.copy2(cp, d / f"cover{cp.suffix.lower() or '.jpg'}"); m["cover"] = f"cover{cp.suffix.lower() or '.jpg'}"
        sp = Path(info.get("subtitle_path") or "")
        if sp.is_file(): shutil.copy2(sp, d / "subtitle.srt")
        m["downloaded_at"] = now(); wj(d / "meta.json", m)
        b = jl(d / "breakdown.json", {}) or {}
        if info.get("description") and len(b.get("parsed_text") or "") < len(info["description"]): b["parsed_text"] = b["caption"] = info["description"]
        for k_ in ("likes", "collects", "comments", "shares"):
            if info.get(k_) is not None: b.setdefault("stats", {})[k_] = info[k_]
        wj(d / "breakdown.json", b)
    if then_teardown:
        import jobs as J
        J.submit("teardown", bid, teardown, bid, lane="dl")   # 12-15：同上，不占 AI 队列
    return {"video": (jl(d / "meta.json", {}) or {}).get("video")}


# ---------------- 转写（没有字幕时用本机识别） ----------------
def asr_srt(video, out_srt):
    tmp = OP.WORK / "asr"; tmp.mkdir(parents=True, exist_ok=True)
    wav = tmp / "a.wav"; js = tmp / "a.json"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True, timeout=600)
    r = subprocess.run([sys.executable, str(ROOT / "motion/tools/transcribe.py"), str(wav), str(js)], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0: raise RuntimeError((r.stderr or r.stdout)[-300:])
    segs = (jl(js, {}) or {}).get("segments", [])
    def ts(t): h, rem = divmod(t, 3600); mi, s = divmod(rem, 60); return f"{int(h):02d}:{int(mi):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    Path(out_srt).write_text("\n".join(f"{i}\n{ts(x['start'])} --> {ts(x['end'])}\n{x['text']}\n" for i, x in enumerate(segs, 1)), encoding="utf-8")
    return len(segs)


# ---------------- AI 拆解报告（快速） ----------------
def teardown(job, bid):
    process = _wb()
    from wbpipe import report_v2
    d = entry(bid); v = post_of(d)
    if v["video_path"] and not v["subtitle_path"]:
        job["progress"] = "没有字幕，本机转写中"
        try:
            asr_srt(v["video_path"], d / "subtitle.srt"); v["subtitle_path"] = str(d / "subtitle.srt")
        except Exception as e:
            job["progress"] = f"转写失败（{str(e)[:60]}），只用简介拆"
    info = {k: v.get(k) for k in ("video_path", "subtitle_path", "duration_sec", "width", "height")}
    if v["video_path"]:
        info["file_size"] = Path(v["video_path"]).stat().st_size
        if not v.get("duration_sec"):
            pr = process.probe_video(Path(v["video_path"])); info.update({k: pr.get(k) for k in ("duration_sec", "width", "height")}); v.update(info)
    job["progress"] = "算硬指标（切镜、语速）"
    metrics = process.compute_metrics(v, info)
    job["progress"] = "AI 正在写拆解报告"
    if v["note_type"] == "normal" and not v["video_path"]:
        imgs = sorted(str(p) for p in (d / "images").glob("*")) if (d / "images").exists() else []
        v["images_json"] = json.dumps(imgs); v["images"] = imgs
        report = process.ai_teardown_image(v, WB_CFG); metrics = report_v2.compute_image_metrics(v)
    else:
        report = process.ai_teardown_v2(v, metrics, WB_CFG)
    v2 = report_v2.build_v2(report, v, metrics, WB_CFG)
    (d / "ai_report.html").write_text(v2["html"], encoding="utf-8")
    b = jl(d / "breakdown.json", {}) or {}
    lead = re.sub(r"</?em>", "", v2.get("lead") or "")
    b["ai_report"] = {"lead": lead, "script_template": v2.get("script_template", ""), "stats": v2.get("stats"), "source_label": v2.get("source_label", ""),
                      "at": now(), "model": ai.config()["providers"][ai.config()["tasks"]["teardown"]]["model"]}
    if lead and not b.get("takeaways"): b["takeaways"] = [lead]
    tr = v2.get("transcript") or []
    if tr and len(b.get("parsed_text") or "") < 300:
        b["parsed_text"] = ((b.get("parsed_text") or "") + "\n\n【字幕】\n" + "\n".join(f"{x.get('t', '')} {x.get('text', '')}" for x in tr)).strip()
    wj(d / "breakdown.json", b)
    return {"lead": lead[:120]}


# ---------------- 对标检测 ----------------
def fit(job, bid):
    d = entry(bid); b = jl(d / "breakdown.json", {}) or {}; m = jl(d / "meta.json", {}) or {}
    pf = BD / "products.md"; products = pf.read_text(encoding="utf-8") if pf.exists() else ""
    if not products.strip(): raise ValueError("还没有产品资料：先在数据目录的 breakdown/products.md 里写上你的产品和目标用户（examples/breakdown/products.md 是模板）")
    if "<!-- 模板" in products: raise ValueError("breakdown/products.md 还是模板：把产品、目标用户改成你自己的，再做对标检测")
    post = {"标题": m.get("title") or (b.get("title") or {}).get("text"), "博主": m.get("creator"), "平台": m.get("platform"), "数据": m.get("likes"),
            "封面文字": (b.get("cover") or {}).get("text"), "开头": b.get("opening"), "结构": b.get("structure"), "值得学": b.get("takeaways"),
            "AI 报告结论": (b.get("ai_report") or {}).get("lead"), "正文 / 转写": (b.get("parsed_text") or (jl(d / "stats.json", {}) or {}).get("full_text") or "")[:5000]}
    cdir = d / "comments"
    imgs = sorted(p for p in cdir.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")) if cdir.exists() else []
    prompt = tpl("fit", products=products, post=json.dumps(post, ensure_ascii=False, indent=1),
                 comments=f"附了 {len(imgs)} 张评论区截图（按顺序是图片）" if imgs else "没有评论区截图")
    job["progress"] = "AI 正在做对标检测" + ("（看评论截图）" if imgs else "")
    if imgs:
        content = [{"type": "text", "text": prompt}] + [ai.image_part(p) for p in imgs[:6]]
        r = ai.chat_json_msgs("fit_image", [{"role": "user", "content": content}], on_text=lambda t: job.__setitem__("text", t))   # 12-15：解析失败带上下文重试一次
    else:
        r = ai.chat_json("fit", "你是增长分析师，只输出 JSON。", prompt, on_text=lambda t: job.__setitem__("text", t))
    r["checked_at"] = time.strftime("%Y-%m-%d %H:%M"); r.setdefault("inputs", {})["comments"] = [f"comments/{p.name}" for p in imgs]
    if r.get("verdict") not in ("强烈推荐对标", "可以对标", "只学形式", "不建议"):
        best = max(r.get("products") or [{}], key=lambda x: (x.get("people_fit", 0) + x.get("need_trigger", 0)))
        r["verdict"] = best.get("verdict") or "只学形式"; r["best"] = r.get("best") or best.get("product", "")
    wj(d / "fit.json", r)
    return {"verdict": r.get("verdict"), "best": r.get("best")}


# ---------------- 深度拆解（看图） ----------------
def _next_dbs():
    n = max([int(x.name[3:]) for x in BD.glob("dbs*") if x.name[3:].isdigit()] or [0]) + 1
    while True:
        try: (BD / f"dbs{n}").mkdir(); return f"dbs{n}"
        except FileExistsError: n += 1


def deep(job, bid):
    d = entry(bid); m = jl(d / "meta.json", {}) or {}; b0 = jl(d / "breakdown.json", {}) or {}
    if bid.startswith("dbs"): raise ValueError("这条已经是深度拆解了")
    vp = post_of(d)["video_path"]; vid = Path(vp) if vp else None
    if not vid or not vid.exists(): raise ValueError("先下载视频，再做深度拆解")
    tmp = OP.WORK / "deep" / bid
    if tmp.exists(): shutil.rmtree(tmp, ignore_errors=True)
    job["progress"] = "抽帧、转写、切镜头（几分钟）"
    args = [sys.executable, str(ROOT / "motion/tools/breakdown.py"), str(vid), str(tmp), "--title", m.get("title") or "", "--creator", m.get("creator") or "",
            "--platform", m.get("platform") or "", "--url", m.get("url") or "", "--likes", m.get("likes") or ""]
    if m.get("cover") and (d / m["cover"]).exists(): args += ["--cover", str(d / m["cover"])]
    r = subprocess.run(args, capture_output=True, text=True, timeout=2400, cwd=str(ROOT))
    if r.returncode != 0: raise RuntimeError("材料包没做出来：" + (r.stderr or r.stdout)[-400:])
    st = jl(tmp / "stats.json", {}) or {}; op = jl(tmp / "opening.json", {}) or {}; mt = jl(tmp / "meta.json", {}) or {}
    covers = sorted(tmp.glob("cover.*")); sheets = sorted(tmp.glob("sheet_*.png"))
    imgs = covers[:1] + ([tmp / "opening_sheet.png"] if (tmp / "opening_sheet.png").exists() else []) + sheets[:4]
    import writer as WR
    lay = "\n".join(ln.split("\n")[0] for ln in WR.layouts_text().split("\n- ") if ln)[:12000]
    prompt = tpl("deep", title=m.get("title") or "", creator=m.get("creator") or "", platform=m.get("platform") or "", likes=m.get("likes") or "",
                 duration=str(mt.get("duration", "")), aspect=mt.get("aspect", ""), stats=json.dumps({k: v for k, v in st.items() if k != "full_text"}, ensure_ascii=False)[:2000],
                 opening=json.dumps(op, ensure_ascii=False)[:1500], transcript=(st.get("full_text") or b0.get("parsed_text") or "")[:6000], layouts=lay)
    job["progress"] = f"AI 正在看 {len(imgs)} 张图写拆解"
    content = [{"type": "text", "text": prompt}] + [ai.image_part(p) for p in imgs]
    bd = ai.chat_json_msgs("deep", [{"role": "user", "content": content}], retries=2, on_text=lambda t: job.__setitem__("text", t))   # 12-16：上游抽帧转写跑了几十分钟，解析给足三次机会
    dbs = _next_dbs(); out = BD / dbs
    for p in list(tmp.iterdir()):
        if p.is_file() and (p.name.startswith(("cover", "sheet_", "opening")) or p.name in ("shots.json", "stats.json", "transcript.json")): shutil.copy2(p, out / p.name)
    if (d / "subtitle.srt").exists(): shutil.copy2(d / "subtitle.srt", out / "subtitle.srt")
    meta = {**mt, "title": m.get("title"), "creator": m.get("creator"), "platform": m.get("platform"), "url": m.get("url"), "likes": m.get("likes"),
            "video": m.get("video"), "cover": mt.get("cover") or (covers[0].name if covers else ""), "from_entry": bid, "deep_by": "工作台 AI"}
    wj(out / "meta.json", meta)
    bd.update(id=dbs, kind="deep_ai", source={"title": m.get("title"), "creator": m.get("creator"), "platform": m.get("platform"), "url": m.get("url"),
              "likes": m.get("likes"), "aspect": mt.get("aspect"), "duration": mt.get("duration")}, stats={k: st.get(k) for k in ("shots", "avg_shot", "chars_per_sec", "speech_ratio") if k in st},
              model=ai.config()["providers"][ai.config()["tasks"]["deep"]]["model"], deep_at=now(), library_applied=False)
    if b0.get("ai_report"): bd["ai_report"] = b0["ai_report"]
    if (d / "ai_report.html").exists(): shutil.copy2(d / "ai_report.html", out / "ai_report.html")
    if (d / "fit.json").exists(): shutil.copy2(d / "fit.json", out / "fit.json")
    wj(out / "breakdown.json", bd)
    m["merged_into"] = dbs; m["merged_at"] = now(); wj(d / "meta.json", m)
    try:
        sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_readme; breakdown_readme.build_all(dbs)
    except Exception as e: print("README / 报告刷新失败：", e)
    shutil.rmtree(tmp, ignore_errors=True)
    return {"dbs": dbs}


LIB_MAP = {   # 候选 → 素材库文件、编号前缀、怎么转
    "title_formula": ("title_formulas", "T", lambda c, t: {"pattern": c.get("pattern"), "use": "", "example": (c.get("examples") or [t])[0]}),
    "opening_pattern": ("opening_patterns", "O", lambda c, t: {"pattern": c.get("pattern"), "first_line_template": c.get("first_line_template", "")}),
    "structure_template": ("structures", "S", lambda c, t: {"name": c.get("name"), "topic_types": [], "roles": [{"role": r} if isinstance(r, str) else r for r in c.get("roles") or []], "timing": c.get("timing", "")}),
    "cover_template": ("cover_templates", "C", lambda c, t: {"name": c.get("layout", "")[:30], "layout": c.get("layout"), "text_rule": c.get("text_rule", ""), "colors": c.get("colors", [])}),
    "packaging_preset": ("packaging_presets", "P", lambda c, t: {"name": c.get("name"), "rules": c.get("rules", []), "file": "待做"}),
}


def apply_library(dbs, keys):
    """在页面上勾选的候选入素材库：追加新条目，from 写 dbs 编号，不改已有条目。"""
    d = entry(dbs); b = jl(d / "breakdown.json", {}) or {}; cand = b.get("candidates") or {}; t = (b.get("title") or {}).get("text", "")
    added = []
    for k in keys:
        if k == "motion_effects":
            f = OP.library_user_path("motion_effects"); arr = jl(f, []) or []
            for x in cand.get("motion_effects") or []:
                n = max([int(re.sub(r"\D", "", e.get("id", "0")) or 0) for e in arr] or [0]) + 1
                arr.append({"id": f"M{n:02d}", "name": x.get("name"), "how": x.get("how", ""), "in": x.get("apply_to") or "待做", "from": dbs}); added.append(f"M{n:02d}")
            wj(f, arr); continue
        if k not in LIB_MAP or not cand.get(k): continue
        name, pre, conv = LIB_MAP[k]; f = OP.library_user_path(name); arr = jl(f, []) or []
        n = max([int(re.sub(r"\D", "", e.get("id", "0")) or 0) for e in arr] or [0]) + 1
        arr.append({"id": f"{pre}{n:02d}", **conv(cand[k], t), "from": dbs}); wj(f, arr); added.append(f"{pre}{n:02d}")
    b["library_applied"] = added; wj(d / "breakdown.json", b)
    try:
        sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_readme; breakdown_readme.build_all(dbs)
    except Exception: pass
    return {"added": added}


# ---------------- 复盘结论 ----------------
def review(job, cid):
    import drafts as D
    sd = D.SCRIPTS / cid; sc = jl(sd / "script.json", {}) or {}
    stats = jl(sd / "stats.json", {}) or {}
    others = []
    for x in D.SCRIPTS.iterdir():
        if x.is_dir() and x.name != cid and (x / "stats.json").exists():
            s = jl(x / "stats.json", {}) or {}; others.append({"topic": (jl(x / "script.json", {}) or {}).get("topic") or x.name, "stats": s})
    draft = {"topic": sc.get("topic"), "titles": sc.get("title_options"), "opening": sc.get("opening"), "packaging": sc.get("packaging_preset"),
             "lines": [l.get("text") for l in sc.get("lines") or []][:40]}
    job["progress"] = "AI 正在复盘"
    r = ai.chat_json("review", "你是内容增长分析师，只输出 JSON。", tpl("review", draft=json.dumps(draft, ensure_ascii=False), stats=json.dumps(stats, ensure_ascii=False)[:6000],
                     others=json.dumps(others, ensure_ascii=False)[:6000]), on_text=lambda t: job.__setitem__("text", t))
    wj(sd / "ai_review.json", {**r, "at": now()})   # 单独存，stats.json 的键是平台名
    rules = r.get("rules") or []
    if rules:
        f = D.SCRIPTS / "修改记录.md"; t = f.read_text(encoding="utf-8") if f.exists() else ""
        f.write_text(t.rstrip("\n") + "\n" + "".join(f"| {time.strftime('%Y-%m-%d')} | {sc.get('topic') or cid}（复盘 · {x.get('scope', '')}） | {str(x.get('what', '')).replace('|', '／')} | {str(x.get('rule', '')).replace('|', '／')} |\n" for x in rules), encoding="utf-8")
    return {"summary": r.get("summary"), "rules": len(rules)}
