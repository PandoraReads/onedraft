"""OneDraft · 账号绑定用的浏览器（12-10）。由 accounts.py 用子进程调用，不直接给人用。

  python accounts_browser.py login <平台> <登录态目录>   弹出浏览器窗口，用户扫码登录；登录成功自动关窗
  python accounts_browser.py fetch <平台> <登录态目录> <原始数据目录>   用保存的登录态打开创作者后台几页，把接口返回的 JSON 全存下来

最后一行输出一个 JSON：{"ok": true/false, ...}。每个平台的登录态是独立的浏览器资料夹（配置目录的 browser/<平台>），只在本机。
"""
import json, sys, time
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

PLAT = {
    "xhs": {"login": "https://creator.xiaohongshu.com/login", "host": "xiaohongshu.com",
            "pages": ["https://creator.xiaohongshu.com/new/home", "https://creator.xiaohongshu.com/statistics/account", "https://creator.xiaohongshu.com/statistics/data-analysis"],
            "bad": ["/login"]},
    "douyin": {"login": "https://creator.douyin.com/", "host": "douyin.com",
               "pages": ["https://creator.douyin.com/creator-micro/home", "https://creator.douyin.com/creator-micro/data-center/operation", "https://creator.douyin.com/creator-micro/revenue"],
               "bad": ["/login", "passport"], "need": "creator-micro"},
    "bili": {"login": "https://passport.bilibili.com/login?gourl=https%3A%2F%2Fmember.bilibili.com%2Fplatform%2Fhome", "host": "bilibili.com",
             "pages": ["https://member.bilibili.com/platform/home", "https://member.bilibili.com/platform/data-up/video/dataCenter/fans", "https://member.bilibili.com/platform/allowance/upMission"],
             "bad": ["passport.bilibili.com"], "cookie": "SESSDATA"},
    "wx": {"login": "https://channels.weixin.qq.com/login.html", "host": "weixin.qq.com",
           "pages": ["https://channels.weixin.qq.com/platform", "https://channels.weixin.qq.com/platform/statistic/follower", "https://channels.weixin.qq.com/platform/statistic/post"],
           "bad": ["login"], "need": "/platform"},
}
ARGS = ["--disable-blink-features=AutomationControlled", "--no-first-run", "--no-default-browser-check"]
BROWSER = {"executable_path": OP.chrome_exe()} if OP.chrome_exe() else {}   # 应用版用内置浏览器；源码运行有 Chrome 就用 Chrome


def out(o):
    print(json.dumps(o, ensure_ascii=False)); sys.stdout.flush()


def logged_in(ctx, page, cfg):
    url = page.url or ""
    if any(b in url for b in cfg["bad"]): return False
    if cfg.get("need") and cfg["need"] not in url: return False
    if cfg.get("cookie"): return any(c["name"] == cfg["cookie"] for c in ctx.cookies())
    return cfg["host"] in url


def login(plat, prof):
    from playwright.sync_api import sync_playwright
    cfg = PLAT[plat]
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(prof, headless=False, args=ARGS, viewport={"width": 1200, "height": 820}, locale="zh-CN", **BROWSER)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(cfg["login"], wait_until="domcontentloaded", timeout=60000)
        t0 = time.time(); seen_bad = False
        while time.time() - t0 < 300:
            time.sleep(2)
            try:
                if page.is_closed(): return out({"ok": False, "msg": "登录窗口被关掉了"})
                url = page.url or ""
                if any(b in url for b in cfg["bad"]) or (cfg.get("need") and cfg["need"] not in url): seen_bad = True
                if (seen_bad or plat == "bili") and logged_in(ctx, page, cfg):
                    time.sleep(3); ctx.close(); return out({"ok": True, "url": url})
            except Exception as e:
                if "closed" in str(e).lower(): return out({"ok": False, "msg": "登录窗口被关掉了"})
        ctx.close(); return out({"ok": False, "msg": "5 分钟内没有登录成功"})


def fetch(plat, prof, raw):
    from playwright.sync_api import sync_playwright
    cfg = PLAT[plat]; Path(raw).mkdir(parents=True, exist_ok=True)
    got = []
    with sync_playwright() as p:
        # 有头但放在屏幕外：比无头模式更不容易被风控当成机器人，也不会挡着用户
        ctx = p.chromium.launch_persistent_context(prof, headless=False, args=ARGS + ["--window-position=-2600,-2600"], viewport={"width": 1280, "height": 900}, locale="zh-CN", **BROWSER)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        def on_resp(r):
            try:
                if cfg["host"] not in r.url or "json" not in (r.headers.get("content-type") or ""): return
                body = r.json()
                fn = f"{len(got):03d}.json"
                (Path(raw) / fn).write_text(json.dumps({"url": r.url, "body": body}, ensure_ascii=False), encoding="utf-8")
                got.append(r.url)
            except Exception: pass
        page.on("response", on_resp)
        expired = False
        for u in cfg["pages"]:
            try:
                page.goto(u, wait_until="domcontentloaded", timeout=45000)
                try: page.wait_for_load_state("networkidle", timeout=15000)
                except Exception: pass
                time.sleep(3)
                if not logged_in(ctx, page, cfg): expired = True; break
            except Exception: pass
        ctx.close()
    if expired: return out({"ok": False, "expired": True, "msg": "登录过期了，点「重新绑定」扫码", "n": len(got)})
    return out({"ok": True, "n": len(got)})


if __name__ == "__main__":
    act, plat, prof = sys.argv[1], sys.argv[2], sys.argv[3]
    try:
        login(plat, prof) if act == "login" else fetch(plat, prof, sys.argv[4])
    except Exception as e:
        out({"ok": False, "msg": f"{type(e).__name__}: {str(e)[:300]}"})
