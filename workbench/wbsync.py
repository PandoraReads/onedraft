"""外部素材库 → OneDraft 对标库，自动同步（可选集成）。

读：workbench/config.json 里 integrations.workbuddy_db 指向的素材库数据库（只读，不改那边任何东西）。没配置就不启用。
同步规则：
- 只同步那边**已经下好视频**、没归档的条目（视频文件要真的在）。
- 对标库里已经有这条帖子（同一个 BV 号 / 笔记号；监控进来的小红书旧条目按标题认）：只补视频、封面、字幕和拆解报告，不新建。
- 没有的：新建 breakdown/wb-<平台>-<帖子号>/，标「来自 WorkBuddy」。
- 视频用硬链接放进 _inbox/对标视频/（同一块盘，不多占空间；硬链接失败才复制），拆解时照常从那里拿。
- 那边的 AI 拆解报告带过来作参考：存成 wb_report.html（卡片上「WorkBuddy 报告」按钮打开），导语和字幕放进正文。
- 在 OneDraft 里删掉的条目（挪进 breakdown/_trash/）不会再同步回来。
触发：工作台开着时每天同步一次（距上次满 24 小时；启动后 30 秒先检查一次）；也可以 python3 workbench/wbsync.py 手动跑。
"""
import json, os, re, shutil, sqlite3, sys, tempfile, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path: sys.path.insert(0, str(HERE))
import od_paths as OP

ROOT = OP.CODE_ROOT
BD = OP.BREAKDOWN
INBOX = OP.INBOX / "对标视频"
WB_DB = OP.integration_path("workbuddy_db")   # 没配置就是 None：同步功能不启用
WB = WB_DB.parent.parent if WB_DB else None
STATE_F = BD / "monitor" / "wbsync.json"
LOCK = threading.Lock()
PLAT_CN = {"xhs": "小红书", "bilibili": "B站", "douyin": "抖音"}
VID_KEY = re.compile(r"/(?:explore|item)/([0-9a-fA-F]{24,32})|(BV[0-9A-Za-z]{10})")


def available():
    """配置了外部素材库数据库且文件在，才启用同步。"""
    return bool(WB_DB and WB_DB.exists())


def now(): return time.strftime("%Y-%m-%d %H:%M:%S")


def _read(p, d=None):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d


def _write(p, data): Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def _key(url):
    m = VID_KEY.search(url or "")
    if not m: return ""
    return f"xhs:{m.group(1)}" if m.group(1) else f"bilibili:{m.group(2)}"


def _fmt(n):
    try: n = int(n or 0)
    except Exception: return str(n)
    return f"{n / 10000:.1f}万" if n >= 10000 else str(n)


def _connect():
    """只读打开；Mac 上直接 mode=ro，打不开（WAL / 沙箱）就复制一份到临时目录读。"""
    try:
        c = sqlite3.connect(f"file:{WB_DB}?mode=ro", uri=True); c.execute("select 1 from videos limit 1"); return c
    except Exception:
        tmp = Path(tempfile.gettempdir()) / "onedraft_wb_media.db"
        shutil.copy2(WB_DB, tmp)
        for ext in ("-wal", "-shm"):
            if Path(str(WB_DB) + ext).exists(): shutil.copy2(str(WB_DB) + ext, str(tmp) + ext)
        return sqlite3.connect(str(tmp))


def _existing():
    """对标库现有条目：帖子 key → 目录；监控进来的小红书按标题 → 目录（匿名拿到的笔记号对不上）。"""
    by_key, by_title = {}, {}
    for d in BD.iterdir():
        if not d.is_dir() or d.name.startswith(("_", ".")) or not (d / "breakdown.json").exists(): continue
        m = _read(d / "meta.json", {}) or {}
        if m.get("merged_into"): continue
        k = _key(m.get("url", ""))
        if d.name.startswith(("mon-", "wb-")):
            p = d.name.split("-", 2)
            if len(p) == 3: by_key.setdefault(f"{p[1]}:{p[2]}", d)
        if k: by_key.setdefault(k, d)
        if m.get("title"): by_title.setdefault(m["title"].strip(), d)
    return by_key, by_title


def _trashed():
    t = BD / "_trash"
    return {x.name.split("_")[0] for x in t.iterdir()} if t.exists() else set()


def _link(src, dst):
    if dst.exists(): return
    try: os.link(src, dst)
    except Exception: shutil.copy2(src, dst)


def _p(x):
    """WorkBuddy 库里的路径有绝对的，也有相对它自己文件夹的（data/covers/27.jpg）。"""
    if not x: return Path("")
    q = Path(x)
    return q if q.is_absolute() else WB / q


def _safe(s, n=24): return re.sub(r"[^\w一-鿿]+", "", s or "")[:n]


def _attach(d, v, t, local_meta, new):
    """把视频、封面、字幕、拆解报告挂到对标条目 d 上。返回做了哪些事。"""
    did = []
    m = _read(d / "meta.json", {}) or {}
    b = _read(d / "breakdown.json", {}) or {}
    plat = v["platform"]; nid = v["note_id"]
    vp = _p(v["video_path"])
    # 视频：已经有能用的就不动
    cur = m.get("video")
    if not (cur and (OP.DATA_ROOT / cur).exists()):
        INBOX.mkdir(parents=True, exist_ok=True)
        day = (v["downloaded_at"] or now())[:10]
        tag = "bili" if plat == "bilibili" else plat
        out = INBOX / f"{day}-{tag}-{nid}-{_safe(v['title'])}.mp4"
        _link(vp, out)
        m["video"] = f"_inbox/对标视频/{out.name}"; did.append("视频")
    # 封面
    cp = _p(v["cover_path"])
    if cp.is_file() and not (m.get("cover") and (d / m["cover"]).exists()):
        ext = cp.suffix.lower() or ".jpg"
        shutil.copy2(cp, d / f"cover{ext}"); m["cover"] = f"cover{ext}"; did.append("封面")
    # 字幕
    sp = _p(v["subtitle_path"])
    if sp.is_file() and not (d / "subtitle.srt").exists():
        shutil.copy2(sp, d / "subtitle.srt"); did.append("字幕")
    # 尺寸 / 时长
    for k_, x in (("duration", v["duration_sec"]), ("width", v["width"]), ("height", v["height"])):
        if x and not m.get(k_): m[k_] = x
    # 拆解报告（作参考）
    if t is not None:
        if t["report_html"] and not (d / "wb_report.html").exists():   # report.html 是 OneDraft 自己生成的，WorkBuddy 的单独存
            (d / "wb_report.html").write_text(t["report_html"], encoding="utf-8"); did.append("拆解报告")
        if not b.get("wb_teardown"):
            lead = re.sub(r"</?em>", "", t["lead"] or "")
            b["wb_teardown"] = {"model": t["model"], "lead": lead, "script_template": t["script_template"] or "", "source_label": t["source_label"] or "",
                                "at": t["updated_at"] or t["created_at"], "note": "WorkBuddy 素材库的 AI 拆解，作参考；OneDraft 的拆解 Skill 会按自己的标准重拆"}
            if lead and not b.get("takeaways"): b["takeaways"] = [lead]
            try: tr = json.loads(t["transcript_json"] or "[]")
            except Exception: tr = []
            if tr and len(b.get("parsed_text") or "") < 200:
                b["parsed_text"] = ((b.get("parsed_text") or "") + "\n\n【字幕】\n" + "\n".join(f"{x.get('t', '')} {x.get('text', '')}" for x in tr)).strip()
            if "拆解报告" not in did: did.append("拆解摘要")
    m["media"] = "video"; m["note_type"] = "video"   # 12-10 WorkBuddy 下到了视频，就是视频帖（采集页可能误标成图文）
    # 采集页存的标题可能是网页标题（「39 【标题 - 博主 | 小红书 …」），换成 WorkBuddy 的干净标题
    wt = (v["title"] or "").strip()
    if wt and ("| 小红书" in (m.get("title") or "") or "小红书 …" in (m.get("title") or "")):
        m["title"] = wt; b.setdefault("title", {})["text"] = wt; b.setdefault("source", {})["title"] = wt
    wa = v["author_name"] or (local_meta or {}).get("author") or ""
    if wa and m.get("creator") in (None, "", "openapi"):   # 采集页拿不到博主时会写成 openapi
        m["creator"] = wa; b.setdefault("source", {})["creator"] = wa
    m["workbuddy"] = {"id": v["id"], "status": v["status"], "synced_at": now()}
    if not m.get("url") and v["source_url"]: m["url"] = v["source_url"]
    _write(d / "meta.json", m); _write(d / "breakdown.json", b)
    return did


def _new_entry(v, local_meta):
    plat = v["platform"]; nid = v["note_id"]; cn = PLAT_CN.get(plat, plat)
    d = BD / f"wb-{plat}-{nid}"; d.mkdir(parents=True, exist_ok=True)
    lm = local_meta or {}
    title = (v["title"] or lm.get("title") or "").strip() or "（无标题）"
    creator = v["author_name"] or lm.get("author") or lm.get("owner") or ""
    likes = f"点赞{_fmt(v['likes'])} 收藏{_fmt(v['collects'])} 评论{_fmt(v['comments'])}（WorkBuddy 采集于 {(v['discovered_at'] or now())[:10]}）"
    desc = (v["description"] or lm.get("desc") or "").strip()
    pub = (v["published_at"] or "")[:10]
    m = {"title": title, "creator": creator, "platform": cn, "url": v["source_url"], "likes": likes, "published": pub, "cover": "",
         "cover_source": "原封面（WorkBuddy 下载）", "imported_from": "WorkBuddy 素材库", "from_workbuddy": True, "media": "video",
         "note_type": v["note_type"] or "video"}
    b = {"id": d.name, "kind": "imported",
         "source": {"title": title, "creator": creator, "platform": cn, "url": v["source_url"], "likes": likes, "published": pub,
                    "note": "从 WorkBuddy 素材库自动同步（视频已下好），还没用 OneDraft 的拆解 Skill 拆版式 / 动效"},
         "topic_type": "", "stats": {"likes": v["likes"], "collects": v["collects"], "comments": v["comments"], "shares": v["shares"], "stats_at": (v["discovered_at"] or now())[:10]},
         "title": {"text": title, "why": ""}, "cover": {"file": "", "source": m["cover_source"]},
         "opening": {"first_3s": desc[:40], "note": "帖子简介的开头，不是逐字稿"} if desc else {},
         "caption": desc, "parsed_text": desc, "structure": [], "motion": [], "candidates": {}, "takeaways": []}
    _write(d / "meta.json", m); _write(d / "breakdown.json", b)
    return d


def sync():
    """跑一轮同步。返回 {new, updated, skipped, errors}。"""
    if not available(): return {"ok": False, "error": "没有配置外部素材库数据库（workbench/config.json 的 integrations.workbuddy_db），同步未启用"}
    if not LOCK.acquire(blocking=False): return {"ok": False, "error": "已经在同步了"}
    res = {"ok": True, "at": now(), "new": [], "updated": [], "errors": []}
    try:
        c = _connect(); c.row_factory = sqlite3.Row
        tds = {r["video_id"]: r for r in c.execute("SELECT * FROM teardowns")}
        rows = c.execute("SELECT * FROM videos WHERE video_path != '' AND archived = 0 ORDER BY id").fetchall()
        st = _read(STATE_F, {}) or {}
        done = st.get("done", {})   # WorkBuddy id → 上次同步时的 status，没变就跳过
        by_key, by_title = _existing(); gone = _trashed()
        for v in rows:
            try:
                if not _p(v["video_path"]).is_file(): continue
                sig = f"{v['status']}|{v['downloaded_at']}|{v['analyzed_at']}"
                key = f"{v['platform']}:{v['note_id']}"
                d = by_key.get(key) or by_key.get(_key(v["source_url"]))
                if d is None and v["title"]: d = by_title.get(v["title"].strip())
                if d is None and f"wb-{v['platform']}-{v['note_id']}" in gone: continue   # 在 OneDraft 删掉的不再同步回来
                if d is not None and done.get(str(v["id"])) == sig and (d / "meta.json").exists() and (_read(d / "meta.json", {}) or {}).get("cover"): continue   # 没封面的再补一次
                local_meta = _read(_p(v["local_dir"]) / "meta.json", {}) if v["local_dir"] else {}
                is_new = d is None
                if is_new: d = _new_entry(v, local_meta); by_key[key] = d
                did = _attach(d, v, tds.get(v["id"]), local_meta, is_new)
                done[str(v["id"])] = sig
                if is_new: res["new"].append(d.name)
                elif did: res["updated"].append(f"{d.name}（补{'、'.join(did)}）")
            except Exception as e:
                res["errors"].append(f"WorkBuddy #{v['id']}：{str(e)[:160]}")
        st.update(done=done, last=res); STATE_F.parent.mkdir(parents=True, exist_ok=True); _write(STATE_F, st)
        if res["new"] or res["updated"]:
            try:
                sys.path.insert(0, str(ROOT / "motion" / "tools")); import breakdown_readme; breakdown_readme.build_all()
            except Exception: pass
        return res
    finally:
        LOCK.release()


def status(): return (_read(STATE_F, {}) or {}).get("last") or {}


INTERVAL_H = 24   # 每天同步一次


def scheduler():
    """工作台开着时：距上次同步满 24 小时就跑一轮（启动 30 秒后先看一次，之后每小时看一次到没到点）。"""
    if not available(): return
    time.sleep(30)
    while True:
        try:
            last = status().get("at")
            due = not last or time.time() - time.mktime(time.strptime(last, "%Y-%m-%d %H:%M:%S")) >= INTERVAL_H * 3600
            if due:
                r = sync()
                if r.get("new") or r.get("updated"): print(f"WorkBuddy 同步：新增 {len(r['new'])} 条，补全 {len(r['updated'])} 条")
        except Exception as e: print("WorkBuddy 同步出错：", e)
        time.sleep(3600)


if __name__ == "__main__":
    print(json.dumps(sync(), ensure_ascii=False, indent=1))
