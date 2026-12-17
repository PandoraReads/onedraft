"""数据复盘：已发布视频的各平台数据快照 + 按元素（包装、开头、结构、标题公式、题材）对比。

数据存在每张草稿卡片的文件夹里：scripts/<卡片>/stats.json
  {"B站": [{"at": "2026-12-05 10:00", "src": "auto", "播放": 1200, "点赞": 80, ...}, ...], "小红书": [...]}
快照只追加不改；页面取每个平台最新一条，并算发布后 1 天 / 7 天的数据（取离那个时间点最近的快照）。
来源：B站用公开接口自动拉（src=auto）；小红书 / 抖音先手动录入（src=manual），之后由复盘 Skill 读创作者中心写入（src=browser）。
"""
import json, re, time, urllib.request
from datetime import datetime
from pathlib import Path

import drafts as D

METRICS = ["播放", "点赞", "收藏", "评论", "分享", "投币", "弹幕", "涨粉", "完播率", "平均观看时长"]
COUNT = ["播放", "点赞", "收藏", "评论", "分享", "投币", "弹幕", "涨粉"]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def now():
    return time.strftime("%Y-%m-%d %H:%M")


def _num(v):
    if v is None or v == "": return None
    if isinstance(v, (int, float)): return v
    s = str(v).strip().replace(",", "")
    m = re.match(r"^([\d.]+)\s*([万wWkK亿]?)$", s)
    if not m: return s          # 百分比、时长等原样保留
    n = float(m.group(1)); u = m.group(2)
    n *= {"万": 1e4, "w": 1e4, "W": 1e4, "k": 1e3, "K": 1e3, "亿": 1e8}.get(u, 1)
    return int(n) if n == int(n) else n


def load(cid):
    return D.jl(D.SCRIPTS / cid / "stats.json", {}) or {}


def add_snapshot(cid, platform, vals, src="manual", at=None):
    D._meta_path(cid)    # 校验卡片编号
    vals = {k: _num(v) for k, v in vals.items() if k in METRICS and _num(v) is not None}
    if not vals: raise ValueError("没有可保存的数据")
    st = load(cid)
    st.setdefault(platform, []).append({"at": at or now(), "src": src, **vals})
    (D.SCRIPTS / cid / "stats.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True}


def bili_fetch(link):
    m = re.search(r"(BV[0-9A-Za-z]{10})", link)
    if not m and "b23.tv" in link:     # 短链先跟一次跳转
        req = urllib.request.Request(link, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=10) as r: m = re.search(r"(BV[0-9A-Za-z]{10})", r.geturl())
    if not m: raise ValueError("链接里找不到 BV 号")
    req = urllib.request.Request(f"https://api.bilibili.com/x/web-interface/view?bvid={m.group(1)}",
                                 headers={"User-Agent": UA, "Referer": "https://www.bilibili.com/"})
    with urllib.request.urlopen(req, timeout=10) as r: j = json.loads(r.read().decode("utf-8"))
    if j.get("code") != 0: raise ValueError(f"B站接口返回：{j.get('message')}")
    s = j["data"]["stat"]
    return {"播放": s.get("view"), "点赞": s.get("like"), "收藏": s.get("favorite"), "评论": s.get("reply"),
            "分享": s.get("share"), "投币": s.get("coin"), "弹幕": s.get("danmaku")}, j["data"].get("pubdate")


def refresh_auto():
    """给所有填了 B站链接的卡片拉一次数据（同一卡片 1 小时内拉过就跳过）。"""
    done, errs = 0, []
    for c in D.list_drafts()["cards"]:
        link = (c["links"] or {}).get("B站")
        if not link: continue
        last = (load(c["id"]).get("B站") or [{}])[-1]
        if last.get("src") == "auto" and last.get("at") and time.time() - time.mktime(time.strptime(last["at"], "%Y-%m-%d %H:%M")) < 3600:
            continue
        try:
            vals, pub = bili_fetch(link)
            add_snapshot(c["id"], "B站", vals, "auto")
            if pub:
                meta = D.jl(D.SCRIPTS / c["id"] / "draft.json", {}) or {}
                pa = meta.setdefault("published_at", {})
                if "B站" not in pa:
                    pa["B站"] = time.strftime("%Y-%m-%d %H:%M", time.localtime(pub))
                    (D.SCRIPTS / c["id"] / "draft.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
            done += 1
        except Exception as e:
            errs.append(f"{c['topic']}：{e}")
    return {"done": done, "errors": errs}


def _t(s):
    try: return datetime.strptime(s, "%Y-%m-%d %H:%M")
    except Exception: return None


def _near(snaps, t0, days):
    """发布后第 days 天附近（±1 天内）最近的一条快照。"""
    if not t0: return None
    best, bd = None, 1e9
    for s in snaps:
        t = _t(s.get("at", ""))
        if not t: continue
        d = abs((t - t0).total_seconds() / 86400 - days)
        if d < bd: best, bd = s, d
    return best if bd <= 1.0 else None


def engage(s):
    v = s.get("播放")
    if not isinstance(v, (int, float)) or v <= 0: return None
    n = sum(s.get(k) or 0 for k in ("点赞", "收藏", "评论", "分享", "投币") if isinstance(s.get(k), (int, float)))
    return round(n / v * 100, 2)


def _pk_name(pid):
    if not pid: return None
    return (D.jl(D.ROOT / "engine/presets/packaging" / f"{pid}.json", {}) or {}).get("name") or pid


def review():
    data = D.list_drafts()
    rows = []
    for c in data["cards"]:
        if c["stage"] != "已发布" and not any((c["links"] or {}).values()): continue
        meta = D.jl(D.SCRIPTS / c["id"] / "draft.json", {}) or {}
        sc = D.jl(D.SCRIPTS / c["id"] / "script.json", {}) or {}
        lu = sc.get("library_used") or {}
        t0_ = (sc.get("title_options") or [None])[0]
        tf = (t0_.get("formula") or "").split(" ")[0] if isinstance(t0_, dict) else None
        st = load(c["id"])
        plats = sorted(set(k for k, v in (c["links"] or {}).items() if v) | set(st.keys()), key=lambda p: D.PLATS.index(p) if p in D.PLATS else 99)
        for pl in plats:
            snaps = st.get(pl) or []
            pub = (meta.get("published_at") or {}).get(pl)
            t0 = _t(pub) if pub else None
            last = snaps[-1] if snaps else {}
            d1, d7 = _near(snaps, t0, 1), _near(snaps, t0, 7)
            rows.append({"card": c["id"], "title": (c["titles"] or [c["topic"]])[0], "cover": (c["covers"] or [None])[0],
                         "aspect": c["aspect"], "platform": pl, "link": (c["links"] or {}).get(pl, ""),
                         "published_at": pub, "days": round((datetime.now() - t0).total_seconds() / 86400, 1) if t0 else None,
                         "last": last, "n_snaps": len(snaps), "engage": engage(last) if last else None,
                         "d1": d1, "d7": d7, "auto": pl == "B站", "ai_review": D.jl(D.SCRIPTS / c["id"] / "ai_review.json"),
                         "tags": {"包装": _pk_name(sc.get("packaging_preset")), "开头": lu.get("O") or sc.get("opening_pattern"),
                                  "结构": lu.get("S") or sc.get("structure"), "标题公式": lu.get("T") or tf,
                                  "题材": sc.get("topic_type"), "画幅": c["aspect"], "时长": sc.get("target_duration")}})
    # 按元素对比：同一平台内，每个元素取值的平均播放 / 平均互动率（至少 2 条才有意义，少于 2 条也列出但标注）
    groups = {}
    for r in rows:
        v = (r["last"] or {}).get("播放")
        if not isinstance(v, (int, float)): continue
        for k, val in r["tags"].items():
            if val in (None, "") or k == "时长": continue
            g = groups.setdefault((r["platform"], k), {}).setdefault(str(val), {"n": 0, "play": 0, "eng": []})
            g["n"] += 1; g["play"] += v
            if r["engage"] is not None: g["eng"].append(r["engage"])
    compare = []
    for (pl, k), vals in groups.items():
        items = [{"value": val, "n": g["n"], "avg_play": round(g["play"] / g["n"]), "avg_engage": round(sum(g["eng"]) / len(g["eng"]), 2) if g["eng"] else None}
                 for val, g in vals.items()]
        if len(items) < 2: continue     # 只有一种取值（比如全是竖版），没得比
        compare.append({"platform": pl, "factor": k, "items": sorted(items, key=lambda x: -x["avg_play"])})
    compare.sort(key=lambda x: (D.PLATS.index(x["platform"]) if x["platform"] in D.PLATS else 99, x["factor"]))
    mock = not rows
    if mock: rows = _mock_rows(); compare = _mock_compare(rows)
    return {"rows": rows, "compare": compare, "metrics": METRICS, "platforms": D.PLATS, "mock": mock}


# ---------------- 12-10 复盘页改版：创作数据 / 视频数据（示例）/ 账号数据 ----------------
import os, random
from datetime import timedelta

import od_paths as OP

ROOT = D.SCRIPTS.parent
ACCOUNTS = OP.DATA / "accounts.json"
CR_KEYS = [("collect", "对标入库"), ("teardown", "AI 拆解"), ("deep", "深度拆解"), ("draft", "新建草稿"), ("voice", "口播稿"),
           ("director", "导演稿"), ("project", "建项目"), ("cut", "剪辑出片"), ("push", "推送剪映"), ("publish", "发布")]


def _born(p):
    st = p.stat()
    return getattr(st, "st_birthtime", None) or min(st.st_mtime, st.st_ctime)


def _day(ts):
    if ts is None: return None
    if isinstance(ts, (int, float)): return time.strftime("%Y-%m-%d", time.localtime(ts))
    s = str(ts).strip()
    return s[:10] if re.match(r"\d{4}-\d{2}-\d{2}", s) else None


def creation(days=30):
    ev = {k: [] for k, _ in CR_KEYS}
    bd = OP.BREAKDOWN
    for d in bd.iterdir() if bd.exists() else []:
        if not d.is_dir() or d.name.startswith(("_", ".")) or d.name in ("library", "monitor") or not (d / "breakdown.json").exists(): continue
        m = D.jl(d / "meta.json", {}) or {}; b = D.jl(d / "breakdown.json", {}) or {}
        if m.get("merged_into"): continue
        ev["collect"].append(_day(m.get("monitored_at") or m.get("pushed_at") or m.get("added_at")) or _day(_born(d)))
        if (b.get("ai_report") or {}).get("at"): ev["teardown"].append(_day(b["ai_report"]["at"]))
        if d.name.startswith("dbs"): ev["deep"].append(_day(_born(d / "breakdown.json")))
    for d in D.SCRIPTS.iterdir() if D.SCRIPTS.exists() else []:
        if not d.is_dir() or d.name.startswith(("_", ".")): continue
        m = D.jl(d / "draft.json", {}) or {}
        if not m and not (d / "script.json").exists(): continue
        ev["draft"].append(_day(m.get("created")) or _day(_born(d)))
        v = D.jl(d / "voice.json")
        if v: ev["voice"].append(_day(v.get("generated_at")) or _day(_born(d / "voice.json")))
        elif (d / "script.json").exists(): ev["voice"].append(_day(_born(d / "script.json")))
        if (d / "script.json").exists(): ev["director"].append(_day(_born(d / "script.json")))
        for pl, t in (m.get("published_at") or {}).items(): ev["publish"].append(_day(t))
    pj = OP.PROJECTS
    for d in pj.iterdir() if pj.exists() else []:
        p = D.jl(d / "project.json")
        if not p or p.get("test"): continue
        ev["project"].append(_day(p.get("created")) or _day(_born(d)))
        st = (D.jl(d / "status.json", {}) or {}).get("stages") or {}
        if (st.get("preview") or {}).get("state") == "done": ev["cut"].append(_day(st["preview"].get("ended")) or _day(_born(d / "status.json")))
        if (st.get("push") or {}).get("state") == "done": ev["push"].append(_day(st["push"].get("ended")) or _day(_born(d / "status.json")))
    today = datetime.now().date()
    dates = [(today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]
    wk0 = (today - timedelta(days=6)).isoformat(); wk1 = (today - timedelta(days=13)).isoformat()
    series, totals = {}, {}
    for k, name in CR_KEYS:
        ds = [x for x in ev[k] if x]
        cnt = {}
        for x in ds: cnt[x] = cnt.get(x, 0) + 1
        series[k] = [cnt.get(x, 0) for x in dates]
        totals[k] = {"name": name, "all": len(ds), "week": sum(1 for x in ds if x >= wk0), "last_week": sum(1 for x in ds if wk1 <= x < wk0)}
    usage = {"calls": 0, "in": 0, "out": 0, "fail": 0, "by_task": {}}
    try:
        import ai
        for ln in ai.USAGE.read_text(encoding="utf-8").splitlines()[-20000:]:
            r = json.loads(ln)
            if (r.get("at") or "")[:10] < dates[0]: continue
            usage["calls"] += 1; usage["in"] += r.get("in", 0); usage["out"] += r.get("out", 0); usage["fail"] += 0 if r.get("ok") else 1
            t = usage["by_task"].setdefault(r.get("task", "?"), 0); usage["by_task"][r.get("task", "?")] = t + 1
    except Exception: pass
    return {"dates": dates, "keys": [{"key": k, "name": n} for k, n in CR_KEYS], "series": series, "totals": totals, "usage": usage}


def _mock_rows():
    """还没有发布数据时的示例行（页面上会明确标「示例数据」）。"""
    rnd = random.Random(7)
    base = [("一句话讲清楚 AI 的五大名词", "概念科普", "反常识提问"), ("Vibe Coding 的 5 个坑", "清单盘点", "结果先行"),
            ("治疗拖延症交给 AI", "经验复盘", "戳痛点"), ("GrokBot 自动化工作流", "工具介绍", "结果先行"),
            ("Zion：自用工具变订阅产品", "实操教程", "抛问题"), ("我用 Claude 把剪辑全自动化了", "实操教程", "结果先行")]
    rows = []
    for i, (t, tt, op) in enumerate(base):
        for pl in ("小红书", "抖音", "B站"):
            play = int(rnd.choice([800, 2400, 5200, 12000, 36000, 88000]) * rnd.uniform(.6, 1.4))
            last = {"播放": play, "点赞": int(play * rnd.uniform(.02, .08)), "收藏": int(play * rnd.uniform(.01, .06)), "评论": int(play * rnd.uniform(.002, .01)),
                    "分享": int(play * rnd.uniform(.002, .02)), "涨粉": int(play * rnd.uniform(.001, .012)), "at": "2026-12-10 09:00", "src": "auto"}
            eng = round(sum(last[k] for k in ("点赞", "收藏", "评论", "分享")) / play * 100, 2)
            rows.append({"card": f"mock{i}", "title": t, "cover": None, "aspect": "9x16", "platform": pl, "link": "", "published_at": f"2026-12-0{i + 1} 20:00",
                         "days": 9 - i, "last": last, "d1": {"播放": int(play * .45)}, "d7": {"播放": int(play * .9)}, "engage": eng, "n_snaps": 3,
                         "tags": {"题材": tt, "开头": op, "包装": rnd.choice(["swiss-dry", "collage-stack", "default"])}, "mock": True})
    return rows


def _mock_compare(rows):
    out = []
    for pl in ("小红书", "抖音", "B站"):
        for f in ("题材", "开头", "包装"):
            g = {}
            for r in rows:
                if r["platform"] != pl: continue
                g.setdefault(r["tags"][f], []).append(r)
            out.append({"platform": pl, "factor": f, "items": sorted([{"value": k, "n": len(v), "avg_play": int(sum(x["last"]["播放"] for x in v) / len(v)),
                        "avg_engage": round(sum(x["engage"] for x in v) / len(v), 2)} for k, v in g.items()], key=lambda x: -x["avg_play"])})
    return out


def accounts():
    """账号数据：粉丝曲线 + 收入。真实数据放在 _data/accounts.json；没有就给示例。"""
    import accounts as ACC
    real = ACC.view()
    if real: return real
    rnd = random.Random(11); today = datetime.now().date()
    dates = [(today - timedelta(days=i)).isoformat() for i in range(89, -1, -1)]
    accs = []
    for pl, name, start, grow in (("小红书", "示例账号", 12000, 38), ("抖音", "示例账号", 5000, 22), ("B站", "示例账号", 3000, 9), ("视频号", "示例账号", 800, 4)):
        n = start; fol = []
        for i, d in enumerate(dates):
            spike = rnd.random() < .06
            n += int(grow * rnd.uniform(.2, 1.8) * (6 if spike else 1)) - (rnd.randint(0, 6) if rnd.random() < .2 else 0)
            fol.append({"date": d, "n": n})
        months = [(today.replace(day=1) - timedelta(days=30 * k)).strftime("%Y-%m") for k in (2, 1, 0)]
        inc = [{"month": m, "items": [{"src": "商单", "amount": rnd.choice([0, 0, 3000, 6000, 8800]) if pl in ("小红书", "抖音") else 0},
                                      {"src": "平台激励", "amount": int(grow * rnd.uniform(8, 20))},
                                      {"src": "带货 / 课程", "amount": rnd.choice([0, 500, 1200, 2600])}]} for m in months]
        accs.append({"platform": pl, "name": name, "followers": fol, "income": inc})
    return {"accounts": accs, "mock": True, "file": OP.rel(ACCOUNTS)}
