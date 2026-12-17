"""对标素材收集辅助：得到笔记（GetNote）解析、本地笔记缓存（SQLite）、推入对标库、小红书图片代理。

数据库：<DATA_ROOT>/collect/xhs.sqlite
  notes      一条笔记一行（id = 笔记 ID 或 gn-<得到笔记ID>）
  categories 笔记分类
  searches   每次解析的记录

命令行：
  python3 workbench/collect.py candidates   列出待拆解候选（JSON）
  python3 workbench/collect.py show <笔记ID> 看一条笔记（JSON）
"""
import hashlib, json, re, sqlite3, sys, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path: sys.path.insert(0, str(HERE))
import od_paths as OP

DB = OP.COLLECT_DIR / "xhs.sqlite"
IMG_CACHE = OP.WORK / "xhs_img"
GN_RAW = OP.WORK / "getnote"
DEFAULT_CATS = [("未分类", "#9CA3AF"), ("AI提效", "#F59E0B"), ("知识管理", "#8B5CF6"),
                ("学习方法", "#EC4899"), ("个人成长", "#06B6D4")]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


# ---------------- 数据库 ----------------
def db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=15)
    c.row_factory = sqlite3.Row
    c.executescript("""
    CREATE TABLE IF NOT EXISTS notes (
      id TEXT PRIMARY KEY, title TEXT, content TEXT, cover TEXT, images TEXT DEFAULT '[]', note_type TEXT,
      category TEXT DEFAULT '未分类', url TEXT, author TEXT, author_id TEXT, avatar TEXT,
      likes INTEGER DEFAULT 0, collects INTEGER DEFAULT 0, comments INTEGER DEFAULT 0, shares INTEGER DEFAULT 0,
      published TEXT, added_at TEXT, updated_at TEXT, is_viral INTEGER DEFAULT 0,
      status TEXT DEFAULT 'new', breakdown_id TEXT, draft_id TEXT, keyword TEXT, source TEXT, search_id INTEGER,
      full INTEGER DEFAULT 0, history TEXT DEFAULT '[]');
    CREATE INDEX IF NOT EXISTS i_notes_status ON notes(status);
    CREATE INDEX IF NOT EXISTS i_notes_cat ON notes(category);
    CREATE TABLE IF NOT EXISTS categories (name TEXT PRIMARY KEY, color TEXT, sort INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS searches (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT, mode TEXT, params TEXT,
      total INTEGER, inserted INTEGER, updated INTEGER, ids TEXT, error TEXT);
    """)
    if not c.execute("SELECT 1 FROM categories LIMIT 1").fetchone():
        c.executemany("INSERT INTO categories(name,color,sort) VALUES(?,?,?)", [(n, col, i) for i, (n, col) in enumerate(DEFAULT_CATS)])
        c.commit()
    return c


def db_ro():
    """只读连接（文件不存在时自动建库）。"""
    if not DB.exists(): db().close()
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); c.row_factory = sqlite3.Row
    return c


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def num(v):
    if v is None or v == "": return 0
    if isinstance(v, (int, float)): return int(v)
    s = str(v).replace(",", "").strip()
    m = re.match(r"^([\d.]+)\s*(万|w|W|千|k|K)?", s)
    if not m: return 0
    return int(float(m.group(1)) * {"万": 1e4, "w": 1e4, "W": 1e4, "千": 1e3, "k": 1e3, "K": 1e3}.get(m.group(2), 1))


def note_id_of(url):
    m = re.search(r"(?:explore|item|discovery/item|notes?)/([0-9a-f]{24})", url or "")
    return m.group(1) if m else None


def upsert(notes, category, keyword, source, search_id, note_type=None):
    con = db(); ins = upd = 0; ids = []
    for n in notes:
        if not n.get("id"): continue
        if not n.get("note_type"): n["note_type"] = note_type or "image"
        ids.append(n["id"])
        old = con.execute("SELECT * FROM notes WHERE id=?", (n["id"],)).fetchone()
        snap = {"at": now(), "likes": n["likes"], "collects": n["collects"], "comments": n["comments"]}
        if old:
            hist = json.loads(old["history"] or "[]")
            if not hist or (hist[-1].get("likes"), hist[-1].get("collects"), hist[-1].get("comments")) != (snap["likes"], snap["collects"], snap["comments"]): hist.append(snap)
            con.execute("""UPDATE notes SET title=COALESCE(NULLIF(?,''),title), content=CASE WHEN ?<>'' THEN ? ELSE content END,
              cover=COALESCE(NULLIF(?,''),cover), images=CASE WHEN ?<>'[]' THEN ? ELSE images END, url=COALESCE(NULLIF(?,''),url),
              author=COALESCE(NULLIF(?,''),author), likes=?, collects=?, comments=?, shares=?, published=COALESCE(NULLIF(?,''),published),
              full=MAX(full,?), updated_at=?, history=? WHERE id=?""",
                        (n["title"], n["content"], n["content"], n["cover"], json.dumps(n["images"]), json.dumps(n["images"]), n["url"], n["author"],
                         n["likes"], n["collects"], n["comments"], n["shares"], n["published"], n.get("full", 0), now(), json.dumps(hist[-30:]), n["id"]))
            upd += 1
        else:
            con.execute("""INSERT INTO notes(id,title,content,cover,images,note_type,category,url,author,author_id,avatar,likes,collects,comments,shares,
              published,added_at,updated_at,keyword,source,search_id,full,history) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (n["id"], n["title"], n["content"], n["cover"], json.dumps(n["images"]), n["note_type"], category or "未分类", n["url"], n["author"],
                         n["author_id"], n["avatar"], n["likes"], n["collects"], n["comments"], n["shares"], n["published"], now(), now(),
                         keyword, source, search_id, n.get("full", 0), json.dumps([snap])))
            ins += 1
    con.commit()
    return ins, upd, ids


# ---------------- 和对标库连接 ----------------
def breakdown_links():
    """对标库里每条拆解的来源链接 → 笔记 ID。"""
    m = {}
    for d in sorted(OP.BREAKDOWN.glob("dbs*")):
        for f in ("meta.json", "breakdown.json"):
            try: j = json.loads((d / f).read_text(encoding="utf-8"))
            except Exception: continue
            u = j.get("url") or (j.get("source") or {}).get("url") or ""
            nid = note_id_of(u)
            if nid: m[nid] = d.name
    return m


def sync_breakdowns(con=None):
    con = con or db()
    for nid, dbs in breakdown_links().items():
        con.execute("UPDATE notes SET status='broken', breakdown_id=? WHERE id=? AND (breakdown_id IS NULL OR breakdown_id<>?)", (dbs, nid, dbs))
    con.commit()


def note_detail(nid, ro=False):
    r = (db_ro() if ro else db()).execute("SELECT * FROM notes WHERE id=?", (nid,)).fetchone()
    if not r: raise ValueError("没有这条笔记")
    d = dict(r); d["images"] = json.loads(d["images"] or "[]"); d["history"] = json.loads(d["history"] or "[]")
    return d


def by_breakdown():
    """dbsN → 收集到的笔记摘要（对标库卡片用）。"""
    con = db(); sync_breakdowns(con)
    return {r["breakdown_id"]: dict(r) for r in con.execute(
        "SELECT id,title,url,keyword,added_at,likes,collects,comments,breakdown_id FROM notes WHERE breakdown_id IS NOT NULL AND breakdown_id<>''")}


def candidates(ro=False):
    return [dict(r) for r in (db_ro() if ro else db()).execute(
        "SELECT id,title,url,author,note_type,likes,collects,comments,cover,category,keyword FROM notes WHERE status='candidate' ORDER BY likes DESC")]


# ---------------- 图片代理（小红书图片不让外链） ----------------
def image(u):
    if not re.match(r"^https?://[^/]*(xhscdn\.com|xiaohongshu\.com)/", u or ""): raise ValueError("只代理小红书图片")
    IMG_CACHE.mkdir(parents=True, exist_ok=True)
    h = hashlib.md5(u.encode()).hexdigest()
    hit = next(IMG_CACHE.glob(h + ".*"), None)
    if hit: return hit
    req = urllib.request.Request(u.replace("http://", "https://", 1), headers={"User-Agent": UA, "Referer": "https://www.xiaohongshu.com/"})
    with urllib.request.urlopen(req, timeout=15) as r: data = r.read()
    ext = "webp" if data[8:12] == b"WEBP" else "png" if data[:4] == b"\x89PNG" else "gif" if data[:3] == b"GIF" else "jpg"
    f = IMG_CACHE / f"{h}.{ext}"; f.write_bytes(data)
    return f


# ---------------- 得到笔记（得到大脑 CLI） ----------------
# 调用本机安装的 getnote / gnote 命令（npm i -g @getnote/cli && getnote setup 完成授权）。
# 只调用 save（用户点击「得到笔记」采集时）和只读的 note / note original / task / doctor。
def _gn_env():
    import os, glob
    home = Path.home(); extra = [str(home / ".npm-global/bin"), "/opt/homebrew/bin", "/usr/local/bin", str(home / ".volta/bin"), str(home / ".local/bin")]
    extra += sorted(glob.glob(str(home / ".nvm/versions/node/*/bin")), reverse=True)
    env = dict(os.environ); env["PATH"] = os.pathsep.join([env.get("PATH", "")] + extra)
    return env


def _gn_bin():
    import shutil
    b = shutil.which("getnote", path=_gn_env()["PATH"]) or shutil.which("gnote", path=_gn_env()["PATH"])
    if not b: raise RuntimeError("没找到 getnote 命令：在终端运行 npm install -g @getnote/cli@latest && getnote setup，装好后重启工作台")
    return b


def gn(*args, timeout=300):
    import subprocess
    r = subprocess.run([_gn_bin(), *args, "-o", "json"], capture_output=True, text=True, timeout=timeout, env=_gn_env())
    out = (r.stdout or "").strip()
    try: j = json.loads(out[out.index("{"):]) if "{" in out else {}
    except Exception: j = {}
    if r.returncode != 0 or j.get("success") is False:
        e = j.get("error") or {}
        msg = e.get("message") or e.get("reason") or (r.stderr or out or "").strip()[-300:] or f"getnote 退出码 {r.returncode}"
        err = RuntimeError(f"得到笔记：{msg}"); err.payload = j; raise err
    return j.get("data", j)


def getnote_status():
    try: return {"ok": True, "doctor": gn("doctor", timeout=60)}
    except Exception as e: return {"ok": False, "error": str(e)}


def getnote_peek(note_type="link"):
    """只读：拿最近一条（默认链接类）笔记的详情，用来核对字段。不创建不修改。"""
    lst = gn("notes", "--limit", "1", *(["--note-type", note_type] if note_type else []), timeout=60)
    ns = lst.get("notes") or []
    if not ns: return {"ok": True, "note": None, "msg": "没有这类笔记"}
    det = gn("note", str(ns[0].get("note_id")), timeout=60)
    n = det.get("note") or det
    return {"ok": True, "keys": sorted(n.keys()), "cover_guess": _find_key(n, COVER_KEYS), "note": det}


def _find_key(o, keys, depth=0):
    """在笔记 JSON 里找第一个名字像封面 / 图片的字段值。"""
    if depth > 6: return ""
    if isinstance(o, dict):
        for k in keys:
            v = o.get(k)
            if isinstance(v, str) and v.startswith("http"): return v
            if isinstance(v, dict):
                for kk in ("url", "src", "url_default", "image_url"):
                    if isinstance(v.get(kk), str) and v[kk].startswith("http"): return v[kk]
            if isinstance(v, list) and v:
                x = v[0]
                if isinstance(x, str) and x.startswith("http"): return x
                if isinstance(x, dict):
                    for kk in ("url", "src", "image_url"):
                        if isinstance(x.get(kk), str) and x[kk].startswith("http"): return x[kk]
        for v in o.values():
            r = _find_key(v, keys, depth + 1)
            if r: return r
    elif isinstance(o, list):
        for v in o[:20]:
            r = _find_key(v, keys, depth + 1)
            if r: return r
    return ""


COVER_KEYS = ("cover", "cover_url", "coverUrl", "cover_image", "thumbnail", "thumb", "poster", "image", "pic", "web_page_cover", "og_image")


def _gn_note(link):
    """保存一个链接到得到大脑 → 等它解析完 → 读详情和原文。返回 (笔记 dict, 原始 JSON)。"""
    try: d = gn("save", link, timeout=600)
    except RuntimeError as e:
        d = (getattr(e, "payload", {}) or {}).get("data") or {}
        if not d.get("task_id"): raise
    nid = ((d.get("note") or {}).get("note_id")) or d.get("note_id")
    tid = d.get("task_id")
    t0 = time.time()
    while not nid and tid and time.time() - t0 < 300:
        time.sleep(5); t = gn("task", tid, timeout=60)
        st = str(t.get("status", "")).lower()
        if st in ("done", "success") and t.get("note_id"): nid = t["note_id"]
        elif st == "failed": raise RuntimeError(f"得到笔记解析失败：{t.get('error_msg') or t.get('msg') or '未知原因'}")
    if not nid: raise RuntimeError("得到笔记还在解析这条链接，过几分钟再点一次采集")
    det = {}
    for _ in range(36):   # AI 生成没完成时正文不全，最多再等 3 分钟
        det = gn("note", str(nid), timeout=60); n = det.get("note") or det
        if str(n.get("generation_status") or "completed") in ("completed", "failed", "unknown"): break
        time.sleep(5)
    n = det.get("note") or det
    try: orig = gn("note", "original", str(nid), timeout=60).get("original") or ""
    except Exception: orig = ""
    wp = n.get("web_page") or {}
    text = wp.get("content") or orig or n.get("content") or ""   # web_page.content = 原笔记正文 + 视频逐字稿
    att = next((x for x in (n.get("attachments") or []) if isinstance(x, dict) and x.get("type") == "link"), {})
    xid = note_id_of(link)
    note = {"id": xid or f"gn-{nid}", "title": att.get("title") or wp.get("title") or n.get("title") or n.get("display_title") or link,
            "content": text, "cover": _find_key(n, COVER_KEYS), "images": [], "note_type": "video" if re.search(r"douyin|bilibili|b23\.tv|v\.|video|视频", link + json.dumps(wp, ensure_ascii=False)[:400]) else "image",
            "url": wp.get("url") or n.get("url") or link, "author": wp.get("author") or (n.get("source") if isinstance(n.get("source"), str) else "") or "",
            "author_id": "", "avatar": "", "likes": 0, "collects": 0, "comments": 0, "shares": 0, "published": "", "full": 1 if text else 0,
            "getnote_id": str(nid), "getnote_url": n.get("note_url") or ""}
    if not note["cover"]: note["cover"] = cover_for(note["url"])   # 得到大脑的接口不返回封面：按平台自己取
    if note["cover"]: note["images"] = [note["cover"]]
    if n.get("content"): note["content"] = text + ("\n\n---\n【得到大脑 AI 总结】\n" + n["content"] if text else n["content"])
    return note, {"save": d, "note": det, "original_len": len(orig)}


def cover_for(url):
    """B站走公开 view 接口；小红书在启用本机 xiaohongshu-mcp 时走 MCP；都不行再试网页 og:image。"""
    try:
        m = re.search(r"(BV[0-9A-Za-z]{10})", url or "")
        if m:
            from mon import adapters
            pic = adapters._bili_view(m.group(1), 20).get("pic") or ""
            if pic: return pic.replace("http://", "https://", 1)
        nid = note_id_of(url)
        if nid:
            from mon import xhs_mcp, adapters
            tok = (urllib.parse.parse_qs(urllib.parse.urlparse(url).query).get("xsec_token") or [""])[0]
            import monitor as _MON
            cli = xhs_mcp.XhsMcp(timeout=40)
            ok = _MON.cfg().get("xhs_use_mcp") and cli.available()[0]
            if ok:
                d = cli.feed_detail(nid, tok)
                for n in adapters._find_notes(d) or [d]:
                    il = n.get("imageList") or n.get("image_list") or []
                    u = (n.get("cover") or {}).get("url") if isinstance(n.get("cover"), dict) else ""
                    u = u or (il[0].get("urlDefault") or il[0].get("url") if il and isinstance(il[0], dict) else "")
                    if u: return ("https:" + u) if u.startswith("//") else u
    except Exception: pass
    c = og_image(url)
    return "" if "picasso-static" in c or "fe-platform" in c else c


def og_image(url):
    """从网页 HTML 里取封面（og:image / 小红书 imageList 第一张）。拿不到返回空串，不报错。"""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"})
        h = urllib.request.urlopen(req, timeout=15).read(1_500_000).decode("utf-8", "ignore")
        for pat in (r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',
                    r'"urlDefault":"(http[^"]+)"', r'"pic":"(http[^"]+)"', r'"cover":\{"url":"(http[^"]+)"'):
            m = re.search(pat, h)
            if m: return m.group(1).encode().decode("unicode_escape").replace("\\u002F", "/").replace("http://", "https://", 1)
    except Exception: pass
    return ""


def getnote_collect(b):
    links = [x.strip() for x in (b.get("links") or []) if x.strip()]
    if not links: raise ValueError("先贴链接")
    GN_RAW.mkdir(parents=True, exist_ok=True)
    con = db()
    cur = con.execute("INSERT INTO searches(at,mode,params) VALUES(?,?,?)", (now(), "getnote", json.dumps(b, ensure_ascii=False))); sid = cur.lastrowid; con.commit()
    found, errs = [], []
    for ln in links:
        try:
            n, raw = _gn_note(ln); found.append(n)
            (GN_RAW / f"{n['getnote_id']}.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception as e: errs.append(f"{ln[:60]}：{e}")
    ins, upd, ids = upsert(found, b.get("category"), "得到笔记", "getnote", sid)
    con.execute("UPDATE searches SET total=?,inserted=?,updated=?,ids=?,error=? WHERE id=?", (len(ids), ins, upd, json.dumps(ids), "\n".join(errs) or None, sid)); con.commit()
    if not found and errs: raise RuntimeError("\n".join(errs))
    return {"search_id": sid, "total": len(ids), "inserted": ins, "updated": upd, "has_more": False, "ids": ids, "errors": errs,
            "no_cover": sum(1 for n in found if not n["cover"])}


# ---------------- 推入对标库 ----------------
def _plat_of(url, nid):
    if re.fullmatch(r"[0-9a-f]{24}", nid or "") or "xiaohongshu" in (url or "") or "xhslink" in (url or ""): return "小红书"
    for k, v in (("bilibili", "B站"), ("b23.tv", "B站"), ("douyin", "抖音"), ("weixin", "公众号"), ("youtube", "YouTube")):
        if k in (url or ""): return v
    return "其他"


def in_library():
    """笔记 ID → 对标库里推进去的条目（col-*）"""
    out = {}
    for d in OP.BREAKDOWN.glob("col-*"):
        out[d.name[4:]] = d.name
    return out


def to_library(b):
    import monitor as MON
    ids = [x for x in (b.get("ids") or []) if x]
    if not ids: raise ValueError("先选笔记")
    have = MON.library_keys(); made, skipped = [], []
    con = db()
    for nid in ids:
        r = con.execute("SELECT * FROM notes WHERE id=?", (nid,)).fetchone()
        if not r: continue
        n = dict(r); url = n.get("url") or ""
        key = MON._post_key(url) or (f"xhs:{nid}" if re.fullmatch(r"[0-9a-f]{24}", nid) else "")
        d = OP.BREAKDOWN / f"col-{nid}"
        if d.exists() or (key and key in have): skipped.append(n.get("title") or nid); continue
        d.mkdir(parents=True)
        cov = ""
        if n.get("cover"):
            try:
                f = image(n["cover"]); cov = "cover" + f.suffix; (d / cov).write_bytes(f.read_bytes())
            except Exception:
                cov = MON.save_cover(d, n["cover"], "xhs" if "xhscdn" in n["cover"] or "xiaohongshu" in n["cover"] else "bilibili")
        plat = _plat_of(url, nid); title = (n.get("title") or "").strip() or "（无标题）"
        likes = f"点赞{MON.fmt_n(n.get('likes'))} 收藏{MON.fmt_n(n.get('collects'))} 评论{MON.fmt_n(n.get('comments'))}（更新于 {(n.get('updated_at') or n.get('added_at') or '')[:10]}）"
        text = n.get("content") or ""
        meta = {"title": title, "creator": n.get("author") or "", "platform": plat, "url": url, "likes": likes, "published": (n.get("published") or "")[:10],
                "cover": cov, "cover_source": "原封面", "imported_from": "笔记收集", "from_collect": True, "collect_id": nid,
                "note_type": n.get("note_type") or "", "pushed_at": now()}
        (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        bdj = {"id": d.name, "kind": "imported", "from_collect": True,
               "source": {"title": title, "creator": meta["creator"], "platform": plat, "url": url, "likes": likes, "published": meta["published"],
                          "note": "推入对标库，只有标题、数据和正文，还没拆版式 / 动效"},
               "topic_type": n.get("category") if n.get("category") not in (None, "", "未分类") else "",
               "stats": {"likes": n.get("likes"), "saves": n.get("collects"), "comments": n.get("comments"), "stats_at": (n.get("updated_at") or "")[:10]},
               "title": {"text": title, "why": ""}, "cover": {"file": cov, "source": meta["cover_source"]},
               "opening": {"first_3s": text[:40], "note": "正文开头，不是逐字稿"} if text else {},
               "caption": "", "parsed_text": text, "structure": [], "motion": [], "candidates": {}, "takeaways": []}
        (d / "breakdown.json").write_text(json.dumps(bdj, ensure_ascii=False, indent=1), encoding="utf-8")
        made.append(d.name)
        if key: have.add(key)
    return {"made": made, "skipped": skipped}


def rows(ids):
    """得到笔记等解析结果，给对标库顶部的结果区用；标出哪些已经在对标库里。"""
    import monitor as MON
    ids = [x for x in (ids or []) if x]
    if not ids: return []
    have = MON.library_keys(); inlib = in_library(); con = db(); out = []
    for nid in ids:
        r = con.execute("SELECT id,title,cover,note_type,url,author,likes,collects,comments,published FROM notes WHERE id=?", (nid,)).fetchone()
        if not r: continue
        n = dict(r); key = MON._post_key(n.get("url") or "") or (f"xhs:{nid}" if re.fullmatch(r"[0-9a-f]{24}", nid) else "")
        n["in_lib"] = inlib.get(nid) or ("已在对标库" if key and key in have else "")
        out.append(n)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    if a[0] == "candidates": print(json.dumps(candidates(ro=True), ensure_ascii=False, indent=1))
    elif a[0] == "show": print(json.dumps(note_detail(a[1], ro=True), ensure_ascii=False, indent=1))
