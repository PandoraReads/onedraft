"""OneDraft · 账号数据（12-10）：绑定创作者后台 → 每天自动读粉丝数（和能读到的平台收入）→ 复盘页「账号数据」。

- 绑定：工作台自带的浏览器窗口（Playwright）扫码登录一次，登录态存在本机配置目录的 browser/<平台>/，不进项目文件夹。
- 读取：每天一次，打开创作者后台几页，把后台接口返回的 JSON 存到配置目录的 accounts_raw/<平台>/<日期>/，从里面找粉丝数、昵称、收入。
- 数据：<数据目录>/_data/accounts.json，粉丝每天一个点；收入按月，分「平台读到的」和「手动补录的平台外收入」。
"""
import importlib.util, json, re, shutil, subprocess, sys, threading, time
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

ROOT = OP.CODE_ROOT
DATA = OP.DATA / "accounts.json"
OC = OP.CONF_DIR
PROF = OC / "browser"
RAW = OC / "accounts_raw"
HERE = Path(__file__).resolve().parent
PLATS = {"xhs": "小红书", "douyin": "抖音", "bili": "B站", "wx": "视频号"}
FANS_KEYS = ["fans_count", "fansCount", "follower_count", "followerCount", "fans_num", "fansNum", "totalFans", "total_fans", "fans", "follower", "followers"]
NAME_KEYS = ["nickname", "nick_name", "nickName", "uname", "name", "user_name", "userName"]
INCOME_KEYS = re.compile(r"(income|revenue|earning|settle|reward|allowance|incentive|commission)", re.I)
BUSY = {}   # plat -> "登录中" / "读取中"
_lock = threading.Lock()


def now(): return time.strftime("%Y-%m-%d %H:%M:%S")


def load():
    try: d = json.loads(DATA.read_text(encoding="utf-8"))
    except Exception: d = {}
    d.setdefault("accounts", {}); d.setdefault("manual_income", [])
    return d


def save(d):
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------- 浏览器组件 ----------------
_pw_cache = {"at": 0, "ok": None}


def browser_ready():
    if OP.IS_FROZEN: return bool(OP.bundled_chromium()) and importlib.util.find_spec("playwright") is not None   # 应用版：浏览器是内置的，不用另外装
    if importlib.util.find_spec("playwright") is None: return False
    if _pw_cache["ok"] and time.time() - _pw_cache["at"] < 600: return True
    try:
        r = subprocess.run([sys.executable, "-c", "from playwright.sync_api import sync_playwright\nimport os\np=sync_playwright().start();print(os.path.exists(p.chromium.executable_path));p.stop()"],
                           capture_output=True, text=True, timeout=60)
        ok = r.stdout.strip().endswith("True")
    except Exception: ok = False
    _pw_cache.update(at=time.time(), ok=ok)
    return ok


def install(job):
    if OP.IS_FROZEN: raise RuntimeError("应用版的浏览器是内置的，出问题请重新安装 OneDraft")
    job["progress"] = "安装 Playwright（Python 包）"
    r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], capture_output=True, text=True, timeout=900)
    if r.returncode: raise RuntimeError("装 Playwright 失败：" + (r.stderr or r.stdout)[-400:])
    job["progress"] = "下载 Chromium 浏览器（约 150MB，几分钟）"
    r = subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], capture_output=True, text=True, timeout=1800)
    if r.returncode: raise RuntimeError("下载浏览器失败：" + (r.stderr or r.stdout)[-400:])
    _pw_cache.update(at=0, ok=None)
    return {"ok": browser_ready()}


def _run(args, timeout):
    r = subprocess.run([sys.executable, str(HERE / "accounts_browser.py"), *args], capture_output=True, text=True, timeout=timeout)
    lines = [l for l in (r.stdout or "").strip().splitlines() if l.startswith("{")]
    if not lines: raise RuntimeError("浏览器没有返回结果：" + (r.stderr or "")[-300:])
    return json.loads(lines[-1])


# ---------------- 绑定 / 读取 ----------------
def bind(job, plat):
    if plat not in PLATS: raise ValueError("不认识的平台")
    if not browser_ready(): raise RuntimeError("还没装浏览器组件，先点「安装浏览器组件」")
    BUSY[plat] = "等你扫码登录"
    job["progress"] = f"已经弹出浏览器窗口，请在窗口里登录{PLATS[plat]}创作者后台（5 分钟内）"
    try:
        r = _run(["login", plat, str(PROF / plat)], 360)
    finally: BUSY.pop(plat, None)
    if not r.get("ok"): raise RuntimeError(r.get("msg") or "登录没成功")
    d = load(); a = d["accounts"].setdefault(plat, {"platform": PLATS[plat], "followers": [], "income": []})
    a.update(bound_at=now(), status="ok", msg=""); save(d)
    job["progress"] = "登录成功，正在读取数据"
    return fetch(job, plat)


def fetch(job, plat):
    d = load(); a = d["accounts"].get(plat)
    if not a or not a.get("bound_at"): raise ValueError(f"{PLATS.get(plat, plat)}还没绑定")
    if not browser_ready(): raise RuntimeError("还没装浏览器组件")
    with _lock:
        BUSY[plat] = "读取中"
        day = time.strftime("%Y-%m-%d"); raw = RAW / plat / day
        if raw.exists(): shutil.rmtree(raw, ignore_errors=True)
        try:
            job["progress"] = f"打开{PLATS[plat]}创作者后台读数据（窗口在屏幕外，不会挡你）"
            r = _run(["fetch", plat, str(PROF / plat), str(raw)], 300)
        finally: BUSY.pop(plat, None)
    d = load(); a = d["accounts"][plat]; a["last_fetch"] = now()
    if not r.get("ok"):
        a["status"] = "expired" if r.get("expired") else "error"; a["msg"] = r.get("msg", ""); save(d)
        raise RuntimeError(a["msg"])
    got = parse_raw(plat, raw)
    if got.get("name"): a["name"] = got["name"]
    if got.get("fans") is not None:
        a["followers"] = [x for x in a.get("followers", []) if x["date"] != day] + [{"date": day, "n": got["fans"]}]
        a["followers"].sort(key=lambda x: x["date"])
        a["status"], a["msg"] = "ok", ""
    else:
        a["status"], a["msg"] = "partial", f"登录正常，但这次没在后台返回里找到粉丝数（存了 {r.get('n', 0)} 个接口返回，需要对接一下）"
    if got.get("income"): a["income_raw"] = got["income"][:20]
    a["raw_dir"] = str(raw); save(d)
    return {"fans": got.get("fans"), "name": got.get("name"), "n": r.get("n"), "msg": a["msg"]}


def _walk(o, path=""):
    if isinstance(o, dict):
        yield path, o
        for k, v in o.items(): yield from _walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o[:200]): yield from _walk(v, f"{path}[{i}]")


def parse_raw(plat, raw):
    """从后台接口返回里找：粉丝数（取最可信的那个字段）、昵称、疑似收入字段（先存下来，等对接）。"""
    best, name, income = None, None, []
    for f in sorted(Path(raw).glob("*.json")):
        try: j = json.loads(f.read_text(encoding="utf-8"))
        except Exception: continue
        url, body = j.get("url", ""), j.get("body")
        for path, dct in _walk(body):
            for rank, k in enumerate(FANS_KEYS):
                v = dct.get(k)
                if isinstance(v, str) and v.isdigit(): v = int(v)
                if isinstance(v, int) and v >= 0 and not isinstance(v, bool):
                    score = (rank, -len(path))
                    if best is None or score < best[0]: best = (score, v, dct)
            for k, v in dct.items():
                if INCOME_KEYS.search(k) and isinstance(v, (int, float, str)) and str(v).replace(".", "", 1).isdigit():
                    income.append({"url": url.split("?")[0], "key": f"{path}.{k}", "value": v})
    if best:
        for k in NAME_KEYS:
            if isinstance(best[2].get(k), str) and best[2][k].strip(): name = best[2][k].strip(); break
    return {"fans": best[1] if best else None, "name": name, "income": income}


def unbind(plat):
    d = load(); d["accounts"].pop(plat, None); save(d)
    shutil.rmtree(PROF / plat, ignore_errors=True)
    return {"ok": True}


def status():
    d = load()
    out = {"browser": browser_ready(), "installed_pkg": importlib.util.find_spec("playwright") is not None, "platforms": []}
    for k, n in PLATS.items():
        a = d["accounts"].get(k) or {}
        f = a.get("followers") or []
        out["platforms"].append({"key": k, "name": n, "bound": bool(a.get("bound_at")), "nick": a.get("name", ""), "status": a.get("status", ""), "msg": a.get("msg", ""),
                                 "last_fetch": a.get("last_fetch", ""), "fans": f[-1]["n"] if f else None, "busy": BUSY.get(k, "")})
    return out


# ---------------- 平台外收入（手动） ----------------
def add_income(b):
    m = (b.get("month") or "").strip()
    if not re.match(r"^\d{4}-\d{2}$", m): raise ValueError("月份写成 2026-12 这样")
    try: amt = float(str(b.get("amount", "")).replace(",", "").replace("¥", ""))
    except ValueError: raise ValueError("金额要是数字")
    pl = b.get("platform") or "平台外"
    d = load()
    d["manual_income"].append({"id": f"m{int(time.time() * 1000)}", "month": m, "platform": pl, "src": (b.get("src") or "其他").strip(), "amount": amt,
                               "note": (b.get("note") or "").strip(), "at": now()})
    save(d); return {"ok": True}


def del_income(iid):
    d = load(); d["manual_income"] = [x for x in d["manual_income"] if x["id"] != iid]; save(d); return {"ok": True}


# ---------------- 给复盘页 ----------------
def view():
    """有绑定数据就给真实数据；一个都没有就返回 None（复盘页用示例数据）。"""
    d = load()
    accs = []
    for k, n in PLATS.items():
        a = d["accounts"].get(k)
        if not a or not a.get("bound_at"): continue
        inc = {}
        for x in a.get("income") or []: inc.setdefault(x["month"], []).extend(x.get("items") or [])
        for x in d["manual_income"]:
            if x["platform"] == n: inc.setdefault(x["month"], []).append({"src": x["src"], "amount": x["amount"], "manual": True, "id": x["id"], "note": x.get("note", "")})
        accs.append({"platform": n, "key": k, "name": a.get("name") or n, "followers": a.get("followers") or [],
                     "income": [{"month": m, "items": v} for m, v in sorted(inc.items())], "status": a.get("status"), "msg": a.get("msg", "")})
    other = {}
    for x in d["manual_income"]:
        if x["platform"] not in PLATS.values(): other.setdefault(x["month"], []).append({"src": x["src"], "amount": x["amount"], "manual": True, "id": x["id"], "note": x.get("note", "")})
    if other: accs.append({"platform": "平台外", "key": "other", "name": "私单 / 课程等", "followers": [], "income": [{"month": m, "items": v} for m, v in sorted(other.items())]})
    if not accs and not d["manual_income"]: return None
    return {"accounts": accs, "manual": d["manual_income"], "mock": False, "file": OP.rel(DATA)}


INTERVAL_H = 24


def scheduler(submit):
    """工作台开着时：每个已绑定的账号，距上次读取满 24 小时就读一次。"""
    time.sleep(90)
    while True:
        try:
            d = load()
            for k, a in d["accounts"].items():
                if not a.get("bound_at") or a.get("status") == "expired": continue
                last = a.get("last_fetch")
                if not last or time.time() - time.mktime(time.strptime(last, "%Y-%m-%d %H:%M:%S")) >= INTERVAL_H * 3600:
                    submit("acc-fetch", "acc:" + k, fetch, k, lane="dl")
        except Exception as e: print("账号数据自动读取出错：", e)
        time.sleep(3600)
