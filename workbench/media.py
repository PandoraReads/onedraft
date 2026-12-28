"""OneDraft · 素材站 B-roll + 配音设置（12-11，参考 MoneyPrinterTurbo 的 material.py）

- 配置：<配置目录>/media_config.json（Key 不进项目文件夹；配置目录见 od_paths.py）
  {"pexels_key", "pixabay_key", "ai_pick": true, "density": "中",
   "tts_provider": "minimax", "minimax": {"key", "model", "base_url", "voices": [{"id", "name", "note"}], "default_voice"},
   "openai" / "fish" / "volc" / "elevenlabs" / "edge": 同样一块，每个配音平台一块（见 TTS_DEFAULTS；平台介绍见 engine/tts.py）}
- 搜索：Pexels / Pixabay 视频搜索，按画幅过滤方向、清晰度、时长；结果缓存 24 小时（Pixabay 要求）。
- 下载：<配置目录>/stock_cache/media/<站点>_<id>.mp4，多个项目共用，不重复下载；来源（作者、原页面）记在 index.json。
- AI 挑片：每个候选取 3 张预览帧拼成一行，几行拼成一张图，交给看图模型挑最贴合这句话的一个。
"""
import hashlib, json, subprocess, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

CONF_DIR = OP.CONF_DIR
CONF = CONF_DIR / "media_config.json"
CACHE = CONF_DIR / "stock_cache"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 OneDraft"
SEARCH_TTL = 24 * 3600
MAX_BYTES = 300 * 1024 * 1024
DENSITY = {"少": "全片 2–3 句配素材", "中": "全片 4–6 句配素材", "多": "全片 6–9 句配素材，痛点、概念、情绪句尽量都配"}
# 每个配音平台的默认项（空串 = 这个平台没有这一项）；平台清单、取 Key 的地址见 engine/tts.py 的 PROVIDER_META
TTS_DEFAULTS = {
    "minimax":    {"model": "speech-2.8-hd", "base_url": "https://api.minimaxi.com/v1/t2a_v2"},
    "openai":     {"model": "gpt-4o-mini-tts", "base_url": "https://api.openai.com/v1/audio/speech"},
    "fish":       {"model": "s1", "base_url": "https://api.fish.audio/v1/tts"},
    "volc":       {"model": "", "base_url": "https://openspeech.bytedance.com/api/v1/tts", "cluster": "volcano_tts"},
    "elevenlabs": {"model": "eleven_multilingual_v2", "base_url": "https://api.elevenlabs.io/v1/text-to-speech"},
    "edge":       {"model": "", "base_url": ""},
}


class MediaError(RuntimeError):
    pass


def _read(p, d):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d


TTS_DEFAULTS = {
    "minimax":    {"model": "speech-2.8-hd", "base_url": "https://api.minimaxi.com/v1/t2a_v2"},
    "openai":     {"model": "gpt-4o-mini-tts", "base_url": "https://api.openai.com/v1/audio/speech"},
    "fish":       {"model": "s1", "base_url": "https://api.fish.audio/v1/tts"},
    "volc":       {"model": "", "base_url": "https://openspeech.bytedance.com/api/v1/tts", "cluster": "volcano_tts"},
    "elevenlabs": {"model": "eleven_multilingual_v2", "base_url": "https://api.elevenlabs.io/v1/text-to-speech"},
    "edge":       {"model": "", "base_url": ""},
}


def config():
    c = _read(CONF, {}) or {}
    c.setdefault("ai_pick", True); c.setdefault("density", "中")
    c.setdefault("pexels_enabled", True); c.setdefault("pixabay_enabled", True)
    tp = str(c.get("tts_provider") or "minimax").strip().lower()
    c["tts_provider"] = tp if tp in TTS_DEFAULTS else "minimax"
    for pid, d in TTS_DEFAULTS.items():
        blk = c.setdefault(pid, {})
        for k, v in d.items():
            if v: blk.setdefault(k, v)
        blk.setdefault("voices", [])
    im = c.setdefault("image", {})
    im.setdefault("model", "gpt-image-1"); im.setdefault("base_url", "https://api.openai.com/v1")
    av = c.setdefault("ai_video", {})
    av.setdefault("protocol", "openai")
    av.setdefault("base_url", "https://api.openai.com/v1")
    av.setdefault("model", "sora-2")
    av.setdefault("duration", 5)
    return c


def save_config(b):
    """设置页保存：Key 传空 = 不改，传 "-" = 清掉。"""
    c = _read(CONF, {}) or {}
    for k in ("pexels_key", "pixabay_key"):
        v = (b.get(k) or "").strip()
        if v == "-": c.pop(k, None)
        elif v: c[k] = v
    for k in ("ai_pick", "density"):
        if k in b and b[k] not in (None, ""): c[k] = b[k]
    tp = (b.get("tts_provider") or "").strip().lower()   # 设置页「设为默认」传来的配音平台
    if tp in TTS_DEFAULTS:
        c["tts_provider"] = tp
    for pid in TTS_DEFAULTS:
        if isinstance(b.get(pid), dict):
            blk = c.setdefault(pid, {}); bp = b[pid]
            v = (bp.get("key") or "").strip()
            if v == "-": blk.pop("key", None)
            elif v: blk["key"] = v
            for k in ("model", "base_url", "default_voice", "app_id", "cluster"):
                if k in bp:
                    val = str(bp.get(k) or "").strip()
                    if val == "-": blk.pop(k, None)
                    elif val or k == "default_voice": blk[k] = val
            if isinstance(bp.get("voices"), list):
                blk["voices"] = [x for x in bp["voices"] if x.get("id")]
    if isinstance(b.get("image"), dict):   # AI 封面的生图接口（OpenAI 兼容 /images/generations）
        im = c.setdefault("image", {}); bi = b["image"]
        v = (bi.get("key") or "").strip()
        if v == "-": im.pop("key", None)
        elif v: im["key"] = v
        for k in ("model", "base_url"):
            if bi.get(k): im[k] = str(bi[k]).strip()
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    if isinstance(b.get("ai_video"), dict):
        av = c.setdefault("ai_video", {}); ba = b["ai_video"]
        v = (ba.get("key") or "").strip()
        if v == "-": av.pop("key", None)
        elif v: av["key"] = v
        for k in ("protocol", "base_url", "model"):
            if k in ba:
                val = str(ba.get(k) or "").strip()
                if val == "-": av.pop(k, None)
                elif val: av[k] = val
        if "duration" in ba and ba["duration"] not in (None, ""):
            try: av["duration"] = max(2, min(15, int(ba["duration"])))
            except Exception: pass
    if isinstance(b.get("ai_image"), dict):
        ai_img = c.setdefault("ai_image", {}); bi = b["ai_image"]
        v = (bi.get("key") or "").strip()
        if v == "-": ai_img.pop("key", None)
        elif v: ai_img["key"] = v
        for k in ("base_url", "model"):
            if k in bi:
                val = str(bi.get(k) or "").strip()
                if val == "-": ai_img.pop(k, None)
                elif val: ai_img[k] = val
    CONF_DIR.mkdir(exist_ok=True)
    CONF.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
    try: CONF.chmod(0o600)
    except Exception: pass
    return public_config()


def _mask(k): return (k[:4] + "…" + k[-4:]) if k and len(k) > 10 else ("已填" if k else "")


def public_config():
    import ai_video as AV
    c = config(); im = c["image"]; av = c.get("ai_video") or {}
    out = {"pexels": _mask(c.get("pexels_key")), "pixabay": _mask(c.get("pixabay_key")), "ai_pick": c["ai_pick"], "density": c["density"],
           "densities": list(DENSITY), "tts_provider": c["tts_provider"],
           "image": {"key": _mask(im.get("key")), "model": im["model"], "base_url": im["base_url"]},
           "ready": bool(c.get("pexels_key") or c.get("pixabay_key")),
           "ai_video_ready": bool(av.get("key") and av.get("base_url")),
           "ai_video_providers": AV.PROVIDER_META,
           "ai_video": {
               "key": _mask(av.get("key")),
               "protocol": av.get("protocol", "openai"),
               "base_url": av.get("base_url", ""),
               "model": av.get("model", ""),
               "duration": int(av.get("duration") or 5),
           },
           "ai_image_ready": bool(ai_res.get("key") and ai_res.get("base_url")),
           "ai_image": {
               "key": _mask(ai_img.get("key")),
               "env_key": _mask(ai_res.get("env_key")),
               "source": ai_res.get("source", ""),
               "base_url": ai_img.get("base_url") or ai_res.get("base_url", ""),
               "model": ai_img.get("model") or ai_res.get("model", ""),
           }}
    for pid in TTS_DEFAULTS:
        blk = c.get(pid) or {}
        out[pid] = {
            "key": _mask(blk.get("key")),
            "model": blk.get("model", ""),
            "base_url": blk.get("base_url", ""),
            "app_id": blk.get("app_id", ""),
            "cluster": blk.get("cluster", ""),
            "voices": blk.get("voices", []),
            "default_voice": blk.get("default_voice", ""),
        }
    return out


# ---------------- 网络 ----------------
def _get_json(url, headers=None, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "ignore")[:200]
        if e.code in (401, 403): raise MediaError(f"Key 不对或没有权限（{e.code}）")
        if e.code == 429: raise MediaError("请求太频繁，额度暂时用完了（429），过一会儿再试")
        raise MediaError(f"素材站报错 {e.code}：{msg}")
    except urllib.error.URLError as e:
        raise MediaError(f"连不上素材站：{e.reason}")
    if body.lstrip().startswith("<"): raise MediaError("素材站返回了网页（可能被拦截验证），过一会儿再试")
    try: return json.loads(body)
    except Exception: raise MediaError("素材站返回的内容读不懂")


def _download(url, out, max_bytes=MAX_BYTES, timeout=120):
    out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_suffix(out.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r, open(tmp, "wb") as fh:
            n = 0
            while True:
                b = r.read(1 << 16)
                if not b: break
                n += len(b)
                if n > max_bytes: raise MediaError("素材太大，跳过")
                fh.write(b)
    except MediaError:
        tmp.unlink(missing_ok=True); raise
    except Exception as e:
        tmp.unlink(missing_ok=True); raise MediaError(f"下载失败：{e}")
    tmp.rename(out); return out


# ---------------- 搜索 ----------------
def _orient_ok(w, h, aspect):
    if not w or not h: return False
    return h > w if aspect == "9x16" else w > h if aspect == "16x9" else True


def _min_short(aspect): return 1080 if aspect in ("9x16", "16x9") else 720


def _pexels(q, aspect, key, n=20):
    prm = {"query": q, "per_page": n, "size": "medium"}
    if aspect in ("9x16", "16x9"): prm["orientation"] = "portrait" if aspect == "9x16" else "landscape"
    j = _get_json("https://api.pexels.com/v1/videos/search?" + urllib.parse.urlencode(prm), {"Authorization": key})
    out = []
    for v in j.get("videos") or []:
        files = [f for f in v.get("video_files") or [] if f.get("link") and f.get("width") and f.get("height") and (f.get("file_type") or "").endswith("mp4")]
        ok = [f for f in files if _orient_ok(f["width"], f["height"], aspect) and min(f["width"], f["height"]) >= _min_short(aspect)]
        if not ok: continue
        f = min(ok, key=lambda f: f["width"] * f["height"])   # 能铺满画面的最小清晰度
        pics = [p.get("picture") for p in sorted(v.get("video_pictures") or [], key=lambda p: p.get("nr", 0)) if p.get("picture")]
        u = v.get("user") or {}
        out.append({"id": f"pexels_{v['id']}", "site": "Pexels", "dur": float(v.get("duration") or 0), "w": f["width"], "h": f["height"],
                    "url": f["link"], "thumb": v.get("image") or (pics[0] if pics else ""), "frames": pics, "page": v.get("url", ""),
                    "author": u.get("name", ""), "author_url": u.get("url", ""), "q": q})
    return out


def _pixabay(q, aspect, key, n=40):
    prm = {"key": key, "q": q[:100], "per_page": n, "video_type": "film", "safesearch": "true"}
    j = _get_json("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(prm))
    out = []
    for v in j.get("hits") or []:
        vids = v.get("videos") or {}
        ok = [(k, r) for k, r in vids.items() if r.get("url") and _orient_ok(r.get("width"), r.get("height"), aspect) and min(r.get("width") or 0, r.get("height") or 0) >= _min_short(aspect)]
        if not ok: continue
        k, r = min(ok, key=lambda kr: kr[1]["width"] * kr[1]["height"])
        thumb = r.get("thumbnail") or next((x.get("thumbnail") for x in vids.values() if x.get("thumbnail")), "")
        out.append({"id": f"pixabay_{v['id']}", "site": "Pixabay", "dur": float(v.get("duration") or 0), "w": r["width"], "h": r["height"],
                    "url": r["url"], "thumb": thumb, "frames": [thumb] if thumb else [], "page": v.get("pageURL", ""),
                    "author": v.get("user", ""), "author_url": f"https://pixabay.com/users/{v.get('user', '')}-{v.get('user_id', '')}/", "q": q})
    return out


def _pexafy(q, aspect, key, n=18):
    prm = {"q": q, "per_page": max(1, min(30, int(n or 18)))}
    if aspect in ("9x16", "3x4", "portrait"): prm["orientation"] = "portrait"
    elif aspect in ("16x9", "landscape"): prm["orientation"] = "landscape"
    elif aspect in ("1x1", "square"): prm["orientation"] = "square"
    j = _get_json("https://api.pexafy.com/api/v1/search/photos?" + urllib.parse.urlencode(prm), {"x-api-key": key})
    if isinstance(j, list):
        raw_items = j
    elif isinstance(j, dict):
        raw_items = j.get("results") or j.get("photos") or j.get("items") or j.get("data") or []
        if isinstance(raw_items, dict):
            raw_items = raw_items.get("results") or raw_items.get("photos") or raw_items.get("items") or []
    else:
        raw_items = []
    out = []
    for idx, it in enumerate(raw_items):
        if not isinstance(it, dict): continue
        urls = it.get("urls") if isinstance(it.get("urls"), dict) else {}
        full_url = (urls.get("full") or urls.get("regular") or it.get("source_image_url") or urls.get("raw") or it.get("url") or "").strip()
        thumb_url = (urls.get("small") or urls.get("thumb") or urls.get("regular") or full_url).strip()
        if not full_url: continue
        attr = it.get("attribution") if isinstance(it.get("attribution"), dict) else {}
        src_site = str(it.get("source") or attr.get("source") or "Pexafy").strip()
        author = str(attr.get("photographer") or attr.get("author") or it.get("photographer") or it.get("author") or "").strip()
        page = str(it.get("source_url") or attr.get("url") or it.get("page_url") or "").strip()
        alt = str(it.get("alt_text") or it.get("description") or it.get("title") or "").strip()
        pid = str(it.get("id") or it.get("photo_id") or idx)
        out.append({
            "id": f"pexafy_{pid}",
            "site": "Pexafy",
            "source": src_site,
            "url": full_url,
            "thumb": thumb_url,
            "w": int(it.get("width") or 0),
            "h": int(it.get("height") or 0),
            "alt": alt,
            "author": author,
            "page": page,
            "license": str(it.get("license") or it.get("license_type") or "").strip(),
            "q": q,
        })
    return out


def search_pexafy(q, aspect="9x16", n=18):
    """通过 Pexafy 搜索免费高清图片（带 24 小时缓存）。"""
    raw_q = (q or "").strip()
    if not raw_q: return []
    c = config()
    key = (c.get("pexafy_key") or "").strip()
    if not key:
        raise MediaError("还没填 Pexafy API Key：到「常用设置 → 素材与配音 → 素材站」里填 Pexafy 的 Key")
    try:
        sq = to_query(raw_q)
    except MediaError:
        sq = raw_q
    cf = CACHE / "search" / (hashlib.md5(f"Pexafy|{sq.lower()}|{aspect}|{n}".encode()).hexdigest() + ".json")
    hit = _read(cf, None)
    if hit and time.time() - hit.get("at", 0) < SEARCH_TTL:
        return hit["items"]
    items = _pexafy(sq, aspect, key, n=n)
    cf.parent.mkdir(parents=True, exist_ok=True)
    cf.write_text(json.dumps({"at": time.time(), "items": items}, ensure_ascii=False))
    return items


def download_image(url, out):
    """下载免费图片到本地路径（上限 30MB）。"""
    out = Path(out)
    _download(url, out, max_bytes=30 * 1024 * 1024, timeout=60)
    if not out.exists() or out.stat().st_size < 100:
        out.unlink(missing_ok=True)
        raise MediaError("下载的图片为空或无效")
    return out


def search(q, aspect="9x16", min_dur=0, sites=None):
    """搜一个关键词，返回候选列表（按已勾选的素材站合并，按时长够不够、站内顺序排）。结果缓存 24 小时。"""
    q = (q or "").strip()
    if not q: return []
    c = config()
    if sites is None:
        sites = []
        if c.get("pexels_enabled", True): sites.append("Pexels")
        if c.get("pixabay_enabled", True): sites.append("Pixabay")
        if not sites:
            raise MediaError("素材站都没勾选：到「常用设置 → 素材与配音 → 素材站」至少勾选 Pexels 或 Pixabay")
    res, errs, matched_key = [], [], False
    for site, fn, key in (("Pexels", _pexels, c.get("pexels_key")), ("Pixabay", _pixabay, c.get("pixabay_key"))):
        if site not in sites or not key: continue
        matched_key = True
        cf = CACHE / "search" / (hashlib.md5(f"{site}|{q.lower()}|{aspect}".encode()).hexdigest() + ".json")
        hit = _read(cf, None)
        if hit and time.time() - hit.get("at", 0) < SEARCH_TTL: items = hit["items"]
        else:
            try: items = fn(q, aspect, key)
            except MediaError as e: errs.append(f"{site}：{e}"); continue
            cf.parent.mkdir(parents=True, exist_ok=True); cf.write_text(json.dumps({"at": time.time(), "items": items}, ensure_ascii=False))
        res.append(items)
    if not res and errs: raise MediaError("；".join(errs))
    if not any(c.get(k) for k in ("pexels_key", "pixabay_key")): raise MediaError("还没填素材站 Key：到「常用设置 → 素材与配音」里填 Pexels 或 Pixabay 的 Key")
    merged, seen = [], set()
    for i in range(max((len(x) for x in res), default=0)):   # 两站交替排，前几个候选两边都有
        for items in res:
            if i < len(items) and items[i]["id"] not in seen: seen.add(items[i]["id"]); merged.append(items[i])
    return sorted(merged, key=lambda x: 0 if x["dur"] >= min_dur else 1)


def test_key(site):
    c = config()
    if site in ("AI 视频", "ai_video"):
        import ai_video as AV
        try: return AV.test_connection(c.get("ai_video") or {})
        except AV.AIVideoError as e: raise MediaError(str(e))
    if site in ("AI 生图", "ai_image"):
        import ai_image as AI_IMG
        try: return AI_IMG.test_connection(c.get("ai_image") or {})
        except AI_IMG.AIImageError as e: raise MediaError(str(e))
    if site in ("Pexafy", "pexafy"):
        key = (c.get("pexafy_key") or "").strip()
        if not key: raise MediaError("还没填 Pexafy 的 Key")
        items = _pexafy("minimalist workspace", "9x16", key, 5)
        return {"ok": True, "n": len(items), "msg": f"连通了，试搜「minimalist workspace」找到 {len(items)} 张免费图片"}
    key = c.get("pexels_key" if site == "Pexels" else "pixabay_key")
    if not key: raise MediaError(f"还没填 {site} 的 Key")
    items = (_pexels if site == "Pexels" else _pixabay)("city night", "9x16", key, 5)
    return {"ok": True, "n": len(items)}


# ---------------- 下载 ----------------
def fetch(cand):
    """下载候选到共享缓存，返回本地路径；来源写进 index.json。"""
    f = CACHE / "media" / f"{cand['id']}.mp4"
    if not f.exists() or f.stat().st_size < 1000: _download(cand["url"], f)
    idx = CACHE / "media" / "index.json"; m = _read(idx, {}) or {}
    m[cand["id"]] = {k: cand.get(k) for k in ("site", "page", "author", "author_url", "dur", "w", "h", "q")}
    idx.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return f


def thumb_file(cand, i=0):
    """候选的第 i 张预览帧（缓存到本地，给 AI 看）。"""
    fr = cand.get("frames") or [cand.get("thumb")]
    url = fr[min(i, len(fr) - 1)] if fr else ""
    if not url: return None
    f = CACHE / "thumbs" / f"{cand['id']}_{i}.jpg"
    if not f.exists():
        try: _download(url, f, 8 * 1024 * 1024, 30)
        except MediaError: return None
    return f


# ---------------- AI 挑片 ----------------
PICK_PROMPT = """你在给短视频配 B-roll 空镜。这句口播是：「{text}」{zh}
图里从上到下是 {n} 个候选素材，每一行是同一段素材按时间顺序抽的几帧，第 1 行是 1 号。
请挑出最贴合这句话意思、画面干净的一个。不要选：画面里有大段文字或字幕、水印、明显的品牌 logo、和这句话无关、画质很差的。
只输出 JSON：{{"pick": 编号（1 开始；全都不合适写 0）, "why": "一句话理由", "bad": [不能用的编号]}}"""


def sheet(cands, out):
    """每个候选 3 帧拼一行（每帧 240×240 等比留黑边），几行竖着拼成一张图。"""
    rows = []
    for c in cands:
        fr = c.get("frames") or []
        idxs = [0, len(fr) // 2, len(fr) - 1] if len(fr) >= 3 else [0, 0, 0]
        fs = [thumb_file(c, i) for i in idxs]
        fs = [f for f in fs if f] or None
        if not fs: continue
        while len(fs) < 3: fs.append(fs[-1])
        rows.append((c, fs))
    if not rows: return None, []
    args, filt = [], []
    for ri, (_, fs) in enumerate(rows):
        for fi, f in enumerate(fs):
            args += ["-i", str(f)]
            filt.append(f"[{ri * 3 + fi}:v]scale=240:240:force_original_aspect_ratio=decrease,pad=240:240:(ow-iw)/2:(oh-ih)/2:color=0x202020,setsar=1[v{ri}_{fi}]")
        filt.append(f"[v{ri}_0][v{ri}_1][v{ri}_2]hstack=3,pad=iw:ih+8:0:0:color=white[r{ri}]")
    filt.append("".join(f"[r{i}]" for i in range(len(rows))) + (f"vstack={len(rows)}[out]" if len(rows) > 1 else "null[out]"))
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", ";".join(filt), "-map", "[out]", "-frames:v", "1", "-q:v", "4", str(out)], capture_output=True, text=True, timeout=90)
    if r.returncode != 0 or not out.exists(): return None, []
    return out, [c for c, _ in rows]


def ai_pick(text, cands, zh="", work=None):
    """返回 (候选, 理由)；模型不可用时返回第一个可用的。"""
    import ai
    if not cands: return None, "没有候选"
    use = cands[:6]
    img, order = sheet(use, Path(work or (CACHE / "sheets")) / f"pick_{hashlib.md5(text.encode()).hexdigest()[:10]}.jpg")
    if not img: return cands[0], "预览图取不到，用了排第一的素材"
    try:
        r = ai.chat_json_msgs("deep", [{"role": "user", "content": [ai.image_part(img), {"type": "text", "text": PICK_PROMPT.format(text=text, zh=f"（意思：{zh}）" if zh else "", n=len(order))}]}], retries=1, max_tokens=1500, timeout=120)   # 12-15：解析失败重试一次
        k = int(r.get("pick") or 0)
        if 1 <= k <= len(order): return order[k - 1], (r.get("why") or "AI 挑的")
        bad = {int(x) for x in r.get("bad") or [] if str(x).isdigit()}
        rest = [c for i, c in enumerate(order, 1) if i not in bad]
        return (rest[0], "AI 觉得都一般，用了没被排除的第一个") if rest else (None, r.get("why") or "AI 觉得候选都不合适")
    except Exception as e:
        return order[0], f"AI 挑片没成功（{str(e)[:60]}），用了排第一的素材"


def to_query(s):
    """搜索词：英文直接用；中文（或一句口播）让模型改写成 1–3 个英文词的具体画面。"""
    s = (s or "").strip()
    if not s or all(ord(ch) < 128 for ch in s): return s
    try:
        import ai
        r = ai.chat_json("intake", "你给短视频找素材站空镜，只输出 JSON。",
                         f"把下面这句话要的画面改写成 Pexels 英文搜索词：1–3 个英文词，写镜头里能拍到的具体东西，不要品牌、名人。输出 {{\"q\": \"...\"}}\n{s}")
        q = (r.get("q") or "").strip()
        if q: return q
    except Exception:
        pass
    raise MediaError("中文搜索词没能翻成英文（模型没连上），直接写英文搜索词试试，比如 person typing laptop")
