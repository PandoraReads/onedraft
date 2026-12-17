"""对标账号监控（12-09）：主页链接 → 识别平台和账号 → 进监控列表；监控中的账号有新帖子，自动把元数据（标题、封面、数据、正文）推进对标库。

数据都在数据目录的 breakdown/monitor/：
  accounts.json  账号列表（monitor = 自动监控，auto_fetch = 发现后自动下载视频到 _inbox/对标视频/，默认关）
  config.json    检查间隔、每个账号看最近几条、小红书 MCP 地址
  runs.jsonl     每次检查的记录
新帖子进对标库：breakdown/mon-<平台>-<帖子ID>/（meta.json + cover.* + breakdown.json，kind = imported，monitor = true）：
只有标题、数据、正文，没有拆版式；要拆就在对标库里点「AI 拆解」或把视频放进 _inbox 走对标拆解。

平台适配在 workbench/mon/：
  小红书：优先本机 xiaohongshu-mcp（浏览器登录态，127.0.0.1:18060，可在设置里关），不可用时匿名抓主页（只能拿元数据）
  B站：yt-dlp 拿 BV 号 + 公开 view 接口补元数据

命令行（可配 launchd 定时）：
  python3 workbench/monitor.py run            检查所有监控中的账号
  python3 workbench/monitor.py list           看账号列表
  python3 workbench/monitor.py show <条目id>…  看对标条目的元数据
  python3 workbench/monitor.py merge <条目id> <dbsN>   拆完后把监控条目并进 dbsN
"""
import json, re, shutil, subprocess, sys, threading, time, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path: sys.path.insert(0, str(HERE))
import od_paths as OP
ROOT = HERE.parent
BD = OP.BREAKDOWN
MD = BD / "monitor"
ACC = MD / "accounts.json"
CFG = MD / "config.json"
RUNS = MD / "runs.jsonl"
INBOX = OP.INBOX / "对标视频"
# 可选集成：config.json 的 integrations.workbuddy_db 指向外部素材库数据库时才启用；小红书下载脚本同理（存在才用）
WORKBUDDY_DB = OP.integration_path("workbuddy_db")
XHS_FETCH = OP.integration_path("xhs_fetch") or (Path.home() / ".workbuddy" / "skills" / "xhs-video-download" / "xhs_fetch.py")
PLAT_CN = {"xhs": "小红书", "bilibili": "B站", "douyin": "抖音"}
DEFAULT_CFG = {"interval_hours": 6, "per_account_limit": 10, "first_import": 10, "only_video": False,
               "xhs_use_mcp": True, "xhs_mcp_url": "http://127.0.0.1:18060/mcp", "request_timeout": 30, "delay_sec": 1.5}
LOCK = threading.Lock()
STATE = {"running": False, "current": "", "started": None, "last": None}


def now(): return time.strftime("%Y-%m-%d %H:%M:%S")


def _read(p, default):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return default


def _write(p, data):
    MD.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8"); tmp.replace(p)


def cfg():
    c = dict(DEFAULT_CFG); c.update(_read(CFG, {}))
    return c


def accounts(): return _read(ACC, [])


def save_accounts(a): _write(ACC, a)


def fmt_n(n):
    try: n = int(n)
    except Exception: return str(n or 0)
    return f"{n / 10000:.1f}万".replace(".0万", "万") if n >= 10000 else str(n)


# ---------------- 账号管理 ----------------
def resolve(url):
    from mon import resolver
    m = re.search(r"https?://\S+", url or "")
    r = resolver.resolve_link(m.group(0) if m else (url or ""))
    r["platform_cn"] = PLAT_CN.get(r["platform"], r["platform"])
    r["exists"] = any(a["platform"] == r["platform"] and a["user_id"] == r["user_id"] for a in accounts())
    return r


def add_account(b):
    a = accounts()
    if not b.get("platform") or not b.get("user_id"): raise ValueError("先解析主页链接")
    for x in a:
        if x["platform"] == b["platform"] and x["user_id"] == b["user_id"]:
            raise ValueError(f"这个账号已经在监控列表里了：{x['name']}")
    acc = {"id": uuid.uuid4().hex[:8], "platform": b["platform"], "user_id": str(b["user_id"]), "name": (b.get("name") or "").strip() or f"{PLAT_CN.get(b['platform'], '')}博主 {b['user_id'][-6:]}",
           "profile_url": b.get("profile_url", ""), "avatar": b.get("avatar", ""), "followers": b.get("followers"), "bio": b.get("bio", ""),
           "extra": b.get("extra") or {}, "monitor": bool(b.get("monitor", True)), "auto_fetch": bool(b.get("auto_fetch", False)),
           "added_at": now(), "last_checked": None, "last_error": "", "last_new": 0, "seen": []}
    a.append(acc); save_accounts(a)
    return acc


def update_account(aid, b):
    a = accounts()
    for x in a:
        if x["id"] == aid:
            for k in ("monitor", "auto_fetch"):
                if k in b: x[k] = bool(b[k])
            nm = (b.get("name") or "").strip()
            if nm and nm != x["name"]:
                x["name"] = nm
                for d in BD.glob(f"mon-{x['platform']}-*"):   # 已经进对标库的帖子也跟着改博主名
                    m = _read(d / "meta.json", {})
                    if m.get("monitor_account") != aid: continue
                    m["creator"] = nm; (d / "meta.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
                    bj = _read(d / "breakdown.json", {})
                    if bj: bj.setdefault("source", {})["creator"] = nm; (d / "breakdown.json").write_text(json.dumps(bj, ensure_ascii=False, indent=1), encoding="utf-8")
            save_accounts(a); return x
    raise ValueError("找不到这个账号")


def delete_account(aid):
    a = accounts(); n = len(a)
    a = [x for x in a if x["id"] != aid]
    if len(a) == n: raise ValueError("找不到这个账号")
    save_accounts(a)
    return {"ok": True}


def import_workbuddy():
    """从外部素材库数据库（config.json 的 integrations.workbuddy_db）把已有的对标账号搬过来（自动监控 / 自动抓取开关照搬）。"""
    import sqlite3
    if not WORKBUDDY_DB or not WORKBUDDY_DB.exists(): raise ValueError("没有配置外部素材库数据库：在 workbench/config.json 的 integrations.workbuddy_db 里填它的路径")
    c = sqlite3.connect(f"file:{WORKBUDDY_DB}?mode=ro", uri=True); c.row_factory = sqlite3.Row
    added, skipped = [], []
    for r in c.execute("SELECT * FROM accounts"):
        try: ex = json.loads(r["extra"] or "{}")
        except Exception: ex = {}
        try:
            add_account({"platform": r["platform"], "user_id": r["user_id"], "name": r["name"], "profile_url": r["profile_url"], "extra": ex,
                         "monitor": bool(r["enabled"]), "auto_fetch": bool(r["auto_fetch"]) if "auto_fetch" in r.keys() else False})
            added.append(r["name"])
        except ValueError: skipped.append(r["name"])
    return {"added": added, "skipped": skipped}


# ---------------- 对标库里已有哪些帖子 ----------------
def _post_key(url):
    u = url or ""
    m = re.search(r"/(?:explore|item|discovery/item)/([0-9a-fA-F]{24,32})", u)
    if m: return "xhs:" + m.group(1)
    m = re.search(r"(BV[0-9A-Za-z]{10})", u)
    if m: return "bilibili:" + m.group(1)
    return ""


def library_keys():
    keys = set()
    for d in BD.iterdir():
        if not d.is_dir() or d.name.startswith(("_", ".")) or d.name in ("library", "monitor"): continue
        if d.name.startswith(("mon-", "wb-")):
            p = d.name.split("-", 2)
            if len(p) == 3: keys.add(f"{p[1]}:{p[2]}")
        m = _read(d / "meta.json", {})
        k = _post_key(m.get("url", ""))
        if k: keys.add(k)
    return keys


# ---------------- 新帖子入库 ----------------
def _curl(url, dest, referer):
    p = subprocess.run(["curl", "-sS", "-L", "--ipv4", "--max-time", "30", "-A", "Mozilla/5.0", "-H", f"Referer: {referer}", "-o", str(dest), "-w", "%{http_code}", url],
                       capture_output=True, timeout=45)
    return p.stdout.decode("utf-8", "ignore").strip() == "200" and dest.exists() and dest.stat().st_size > 1000


def save_cover(d, url, platform):
    if not url: return ""
    url = "https:" + url if url.startswith("//") else url.replace("http://", "https://", 1)
    ref = "https://www.xiaohongshu.com/" if platform == "xhs" else "https://www.bilibili.com/"
    tmp = d / "cover.download"
    for u in (url, url.replace("https://", "http://", 1)):
        try:
            if _curl(u, tmp, ref):
                head = tmp.read_bytes()[:16]
                ext = "jpg" if head.startswith(b"\xff\xd8") else "png" if head.startswith(b"\x89PNG") else "webp" if head[8:12] == b"WEBP" else ""
                if ext:
                    tmp.replace(d / f"cover.{ext}"); return f"cover.{ext}"
        except Exception: pass
    tmp.unlink(missing_ok=True)
    return ""


def ingest(v, acc):
    plat = v["platform"]; nid = v["note_id"]
    d = BD / f"mon-{plat}-{nid}"
    d.mkdir(parents=True, exist_ok=True)
    cn = PLAT_CN.get(plat, plat)
    url = v.get("source_url") or ""
    likes = f"点赞{fmt_n(v.get('likes'))} 收藏{fmt_n(v.get('collects'))} 评论{fmt_n(v.get('comments'))}（对标监控采集于 {now()[:10]}）"
    ex = v.get("extra") or {}
    if ex.get("play"): likes = f"播放{fmt_n(ex['play'])} " + likes
    cov = save_cover(d, v.get("cover_url", ""), plat)
    pub = (v.get("published_at") or "")[:10]
    title = (v.get("title") or "").strip() or "（无标题）"
    desc = (v.get("description") or "").strip()
    meta = {"title": title, "creator": acc["name"] or v.get("author_name", ""), "platform": cn, "url": url, "likes": likes, "published": pub,
            "cover": cov, "cover_source": "原封面（对标监控抓取）", "imported_from": "对标监控", "monitor": True, "monitor_account": acc["id"],
            "monitored_at": now(), "note_type": v.get("note_type", ""), "duration": ex.get("duration"), "stats_raw": {k: v.get(k) for k in ("likes", "collects", "comments", "shares")}}
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    b = {"id": d.name, "kind": "imported", "monitor": True,
         "source": {"title": title, "creator": meta["creator"], "platform": cn, "url": url, "likes": likes, "published": pub,
                    "note": f"对标监控自动入库（{acc['name']}的新帖子），只有标题、数据和正文，还没拆版式 / 动效"},
         "topic_type": "", "stats": meta["stats_raw"] | {"play": ex.get("play"), "stats_at": now()[:10]},
         "title": {"text": title, "why": ""}, "cover": {"file": cov, "source": meta["cover_source"]},
         "opening": {"first_3s": desc[:40], "note": "帖子简介的开头，不是逐字稿"} if desc else {},
         "caption": desc, "parsed_text": desc, "structure": [], "motion": [], "candidates": {}, "takeaways": []}
    (d / "breakdown.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "monitor.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def fetch_video(v, d):
    """自动抓取开着时：下载原视频到 _inbox/对标视频/，等对标拆解 Skill 来拆。"""
    if (v.get("note_type") or "video") != "video": return ""
    INBOX.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^\w一-鿿]+", "", v.get("title") or "")[:24]
    tag = "bili" if v["platform"] == "bilibili" else v["platform"]
    out = INBOX / f"{time.strftime('%Y-%m-%d')}-{tag}-{v['note_id']}-{safe}.mp4"
    if out.exists(): return out.name
    url = v.get("source_url", "")
    if v["platform"] == "xhs" and XHS_FETCH.exists():
        tmpd = OP.WORK / "monitor_dl"; tmpd.mkdir(parents=True, exist_ok=True)
        p = subprocess.run([sys.executable, str(XHS_FETCH), url, "--out", str(tmpd)], capture_output=True, timeout=1200)
        hits = sorted(tmpd.glob(f"xhs-{v['note_id']}*/video.mp4"))
        if p.returncode != 0 or not hits: raise RuntimeError(((p.stderr or p.stdout).decode("utf-8", "ignore").strip() or "下载失败")[-300:])
        shutil.move(str(hits[-1]), str(out))
    else:
        yt = shutil.which("yt-dlp")
        if not yt: raise RuntimeError("没有 yt-dlp（brew install yt-dlp）")
        fmt = "bv*[vcodec^=avc][height<=1080]+ba[acodec^=mp4a]/bv*[vcodec^=avc][height<=1080]+ba/b[vcodec^=avc][height<=1080]/bv*[height<=1080]+ba/b[height<=1080]/best"
        p = subprocess.run([yt, "-f", fmt, "--merge-output-format", "mp4", "-o", str(out), url], capture_output=True, timeout=1500)
        if p.returncode != 0 or not out.exists(): raise RuntimeError((p.stderr.decode("utf-8", "ignore") or "yt-dlp 失败")[-300:])
    m = _read(d / "meta.json", {}); m["video"] = f"_inbox/对标视频/{out.name}"
    (d / "meta.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return out.name


def check_account(acc, c, have):
    from mon import adapters
    dc = dict(c); dc["per_account_limit"] = int(c["per_account_limit"])
    vids = adapters.discover({"platform": acc["platform"], "user_id": acc["user_id"], "name": acc["name"], "profile_url": acc["profile_url"]}, dc)
    first = not acc.get("last_checked")
    new = [v for v in vids if f"{v['platform']}:{v['note_id']}" not in have and v["note_id"] not in acc.get("seen", [])]
    if first: new = new[:int(c.get("first_import", 10))]
    made, fetched, errs = [], [], []
    old_by_title = {}
    for x in BD.glob(f"mon-{acc['platform']}-*"):
        m = _read(x / "meta.json", {})
        if m.get("monitor_account") == acc["id"] and m.get("title"): old_by_title[m["title"].strip()] = x
    for v in new:
        o = old_by_title.get((v.get("title") or "").strip())
        if o is not None and o.name != f"mon-{v['platform']}-{v['note_id']}":
            # 12-09：同一条帖子换了笔记号（匿名 → 登录态），旧条目挪进 _trash，用新的（带笔记自己的访问参数，能下载）
            tr = BD / "_trash"; tr.mkdir(parents=True, exist_ok=True)
            shutil.move(str(o), str(tr / f"{o.name}_{time.strftime('%Y%m%d-%H%M%S')}_换号"))
        if v.get("extra", {}).get("meta_error"): errs.append(f"{v['note_id']}：{v['extra']['meta_error'][:80]}"); continue
        try:
            d = ingest(v, acc); made.append(d.name); have.add(f"{v['platform']}:{v['note_id']}")
            if acc.get("auto_fetch"):
                try:
                    f = fetch_video(v, d)
                    if f: fetched.append(f)
                except Exception as e: errs.append(f"下载《{v.get('title', '')[:16]}》失败：{str(e)[:160]}")
        except Exception as e: errs.append(f"{v['note_id']}：{str(e)[:160]}")
    acc["seen"] = list(dict.fromkeys([v["note_id"] for v in vids] + acc.get("seen", [])))[:300]
    return made, fetched, errs, len(vids)


def run(only=None):
    """检查监控中的账号（only = 账号 id，只查这一个；手动点「立即检查」时不管 monitor 开关）。"""
    if not LOCK.acquire(blocking=False): return {"ok": False, "error": "已经在检查了，等这轮跑完"}
    STATE.update(running=True, started=now(), current="")
    rec = {"at": now(), "accounts": [], "new": 0, "fetched": 0}
    try:
        c = cfg(); have = library_keys()
        for acc in accounts():
            if only and acc["id"] != only: continue
            if not only and not acc.get("monitor"): continue
            STATE["current"] = acc["name"]
            r = {"id": acc["id"], "name": acc["name"]}
            try:
                made, fetched, errs, n = check_account(acc, c, have)
                r.update(found=n, new=made, fetched=fetched, errors=errs)
                acc.update(last_error="；".join(errs)[:400], last_new=len(made))
                rec["new"] += len(made); rec["fetched"] += len(fetched)
            except Exception as e:
                r["error"] = str(e)[:300]; acc["last_error"] = str(e)[:400]
            acc["last_checked"] = now()
            a = accounts()   # 只回写这个账号的状态，别覆盖检查期间在页面上改的开关
            for x in a:
                if x["id"] == acc["id"]:
                    x.update({k: acc[k] for k in ("last_checked", "last_error", "last_new", "seen")})
            save_accounts(a)
            rec["accounts"].append(r)
            time.sleep(float(c.get("delay_sec", 1.5)))
        MD.mkdir(parents=True, exist_ok=True)
        with RUNS.open("a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if rec["new"]:
            try:
                sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_readme; breakdown_readme.build_all()
            except Exception: pass
        return {"ok": True, **rec}
    finally:
        STATE.update(running=False, current="", last=rec); LOCK.release()


def run_async(only=None):
    if STATE["running"]: return {"ok": False, "error": "已经在检查了，等这轮跑完"}
    threading.Thread(target=run, args=(only,), daemon=True).start()
    return {"ok": True, "started": True}


def last_runs(n=5):
    try: lines = RUNS.read_text(encoding="utf-8").strip().splitlines()[-n:]
    except Exception: return []
    return [json.loads(x) for x in reversed(lines)]


def status():
    a = accounts()
    for x in a: x.pop("seen", None)
    c = cfg(); runs = last_runs()
    nxt = None
    if runs and any(x.get("monitor") for x in a):
        t = time.mktime(time.strptime(runs[0]["at"], "%Y-%m-%d %H:%M:%S")) + float(c["interval_hours"]) * 3600
        nxt = time.strftime("%Y-%m-%d %H:%M", time.localtime(t))
    mcp = None
    return {"accounts": a, "config": c, "running": STATE["running"], "current": STATE["current"], "runs": runs, "next": nxt,
            "workbuddy_db": bool(WORKBUDDY_DB and WORKBUDDY_DB.exists()), "mcp": mcp}


def save_config(b):
    c = cfg()
    for k in ("interval_hours", "per_account_limit", "first_import"):
        if k in b: c[k] = max(1, int(float(b[k])))
    if "only_video" in b: c["only_video"] = bool(b["only_video"])
    if "xhs_use_mcp" in b: c["xhs_use_mcp"] = bool(b["xhs_use_mcp"])   # 12-09 小红书走 BitBrowser 登录态
    _write(CFG, c); return c


def xhs_check():
    """12-09：看本机 xiaohongshu-mcp 通不通、BitBrowser 里登没登录小红书。"""
    sys.path.insert(0, str(ROOT / "workbench"))
    from mon import xhs_mcp
    cli = xhs_mcp.XhsMcp(cfg().get("xhs_mcp_url", xhs_mcp.DEFAULT_MCP_URL), timeout=8)
    ok, why = cli.available()
    if not ok and ("Connection refused" in why or "urlopen" in why or "timed out" in why):
        why = "连不上 xiaohongshu-mcp（127.0.0.1:18060 没开）"
    return {"ok": ok, "msg": why}


def scheduler():
    """工作台开着时在后台按间隔检查（默认 6 小时一次；启动后 2 分钟先跑一次到点的）。"""
    time.sleep(120)
    while True:
        try:
            c = cfg(); runs = last_runs(1)
            due = not runs or time.time() - time.mktime(time.strptime(runs[0]["at"], "%Y-%m-%d %H:%M:%S")) >= float(c["interval_hours"]) * 3600
            if due and any(x.get("monitor") for x in accounts()): run()
        except Exception as e: print("对标监控出错：", e)
        time.sleep(600)


# ---------------- 一键拆解：排队 + 按需下载（12-09） ----------------
FETCHING = {}   # 条目 id → 状态文字（下载中 / 失败原因）


def queue(bid, on=True):
    """把一条对标（监控新帖 / 导入的）标成「排队待拆」。真正的拆解由对标拆解 Skill 做：在 Claude 里说「拆排队的视频」。"""
    d = BD / bid; mp = d / "meta.json"
    if not mp.exists(): raise ValueError("找不到这条对标")
    m = _read(mp, {})
    if on: m["breakdown_queued"] = now()
    else: m.pop("breakdown_queued", None)
    mp.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True, "queued": m.get("breakdown_queued", ""), "n": len(queued())}


def show(ids):
    """「拆对标库 <条目id>…」用：列出这些对标条目的元数据（JSON），给对标拆解 Skill 读。"""
    out = []
    for bid in ids:
        d = BD / bid; m = _read(d / "meta.json", {})
        if not m: out.append({"id": bid, "error": "找不到这条"}); continue
        v = m.get("video") or ""
        b = _read(d / "breakdown.json", {})
        out.append({"id": bid, "title": m.get("title"), "creator": m.get("creator"), "platform": m.get("platform"), "url": m.get("url"),
                    "likes": m.get("likes"), "published": m.get("published"), "note_type": m.get("note_type", ""), "video": v,
                    "video_ready": bool(v) and Path(OP.resolve(v)).exists(), "cover": f"breakdown/{bid}/{m['cover']}" if m.get("cover") else "",
                    "text": (b.get("parsed_text") or "")[:3000], "merged_into": m.get("merged_into", "")})
    return out


def queued():
    out = []
    for d in sorted(BD.iterdir()):
        mp = d / "meta.json"
        if not d.is_dir() or not mp.exists(): continue
        m = _read(mp, {})
        if not m.get("breakdown_queued") or m.get("merged_into"): continue
        v = m.get("video") or ""
        out.append({"id": d.name, "title": m.get("title"), "creator": m.get("creator"), "platform": m.get("platform"), "url": m.get("url"),
                    "likes": m.get("likes"), "published": m.get("published"), "video": v, "video_ready": bool(v) and Path(OP.resolve(v)).exists(),
                    "cover": f"breakdown/{d.name}/{m['cover']}" if m.get("cover") else "", "queued_at": m["breakdown_queued"]})
    return out


def merge(bid, dbs):
    """Skill 拆完后调用：监控条目并进 dbsN（对标库只显示 dbsN），排队标记去掉。"""
    mp = BD / bid / "meta.json"; m = _read(mp, {})
    m["merged_into"] = dbs; m.pop("breakdown_queued", None); m["merged_at"] = now()
    mp.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True}


def fetch_async(bid):
    d = BD / bid; v = _read(d / "monitor.json", {})
    if not v: raise ValueError("这条不是监控进来的，没有下载信息；把视频自己放进 _inbox/对标视频/ 就行")
    if FETCHING.get(bid) == "下载中": return {"ok": True, "status": "下载中"}
    def job():
        FETCHING[bid] = "下载中"
        try: fetch_video(v, d); FETCHING.pop(bid, None)
        except Exception as e: FETCHING[bid] = f"下载失败：{str(e)[:160]}"
    threading.Thread(target=job, daemon=True).start()
    return {"ok": True, "status": "下载中"}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "run": print(json.dumps(run(), ensure_ascii=False, indent=1))
    elif cmd == "show": print(json.dumps(show(sys.argv[2:]), ensure_ascii=False, indent=1))
    elif cmd == "queue": print(json.dumps(queued(), ensure_ascii=False, indent=1))
    elif cmd == "merge": print(merge(sys.argv[2], sys.argv[3]))
    elif cmd == "list":
        for a in accounts(): print(f"{'●' if a.get('monitor') else '○'} {PLAT_CN.get(a['platform'], a['platform'])} {a['name']} · 上次检查 {a.get('last_checked') or '—'} {a.get('last_error') or ''}")
    else: print(__doc__)
